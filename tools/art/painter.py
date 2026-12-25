"""Local painting daemon: runs SDXL-base on this machine's CPU (no network, no metered API).
Watches a queue folder for JSON jobs:
 {name, prompt, neg, w, h, seed, steps, cfg, init, strength, mask, feather, ref, refw}
Writes <out>/<name>.png (+ .json). Jobs are processed in name order of the queue files."""
import os,sys,json,time,glob,torch,numpy as np
from PIL import Image,ImageFilter
from diffusers import UNet2DConditionModel,AutoencoderKL,DPMSolverMultistepScheduler
from transformers import CLIPTextModel,CLIPTextModelWithProjection,CLIPTokenizer
M,Q,O=sys.argv[1:4]
torch.set_num_threads(4); torch.set_grad_enabled(False)
bf=torch.bfloat16
print('loading',flush=True); t=time.time()
tk1=CLIPTokenizer.from_pretrained(M+'/tokenizer'); tk2=CLIPTokenizer.from_pretrained(M+'/tokenizer_2')
te1=CLIPTextModel.from_pretrained(M+'/text_encoder',dtype=torch.float32); te2=CLIPTextModelWithProjection.from_pretrained(M+'/text_encoder_2',dtype=bf)
unet=UNet2DConditionModel.from_pretrained(M+'/unet',torch_dtype=bf).to(memory_format=torch.channels_last).eval()
vae=AutoencoderKL.from_pretrained(M+'/vae',torch_dtype=bf).to(memory_format=torch.channels_last).eval()
vae32=AutoencoderKL.from_pretrained(M+'/vae',torch_dtype=torch.float32).eval()   # encoding needs the precision; decoding does not
print('loaded',time.time()-t,flush=True)
# -- reference attention: while painting, self-attention may also look at an earlier painting, so a face stays the same face
class RefProc:
    mode='off'; w=1.0
    def __init__(s): s.mem=None
    def __call__(s,attn,hidden_states,encoder_hidden_states=None,attention_mask=None,temb=None,**k):
        x=hidden_states; kv=x; bias=None
        if RefProc.mode=='write': s.mem=x
        elif RefProc.mode=='read' and s.mem is not None:
            kv=torch.cat([x,s.mem],1)
            if RefProc.w!=1:
                bias=torch.zeros(1,1,x.shape[1],kv.shape[1],dtype=x.dtype); bias[...,x.shape[1]:]=float(np.log(RefProc.w))
        b,n,_=x.shape; h=attn.heads
        f=lambda y:y.view(b,-1,h,y.shape[-1]//h).transpose(1,2)
        o=torch.nn.functional.scaled_dot_product_attention(f(attn.to_q(x)),f(attn.to_k(kv)),f(attn.to_v(kv)),attn_mask=bias)
        return attn.to_out[0](o.transpose(1,2).reshape(b,n,-1))
procs=dict(unet.attn_processors)
for k in procs:
    if 'attn1' in k and (k.startswith('up_blocks') or k.startswith('mid_block')): procs[k]=RefProc()
unet.set_attn_processor(procs)
cache={}
def cached_unet(x,t,ctx,tv,ids,store,full):
    """UNet pass that can reuse the deep half of the network from the previous step (DeepCache idea): ~10x cheaper pass."""
    te=unet.time_embedding(unet.time_proj(t.expand(1)).to(bf))
    ids_=unet.add_time_proj(ids.flatten()).reshape(1,-1); te=te+unet.add_embedding(torch.cat([tv,ids_],-1).to(bf))
    x=unet.conv_in(x); res=(x,); d=unet.down_blocks
    h,r=d[0](hidden_states=x,temb=te); res+=r
    if full:
        keep=res
        for b in d[1:]:
            h,r=(b(hidden_states=h,temb=te,encoder_hidden_states=ctx) if getattr(b,'has_cross_attention',False) else b(hidden_states=h,temb=te)); res+=r
        h=unet.mid_block(h,te,encoder_hidden_states=ctx)
        for b in unet.up_blocks[:-1]:
            n=len(b.resnets); r=res[-n:]; res=res[:-n]
            h=(b(hidden_states=h,temb=te,res_hidden_states_tuple=r,encoder_hidden_states=ctx) if getattr(b,'has_cross_attention',False) else b(hidden_states=h,temb=te,res_hidden_states_tuple=r))
        store['h']=h; res=keep
    b=unet.up_blocks[-1]; n=len(b.resnets)
    h=b(hidden_states=store['h'],temb=te,res_hidden_states_tuple=res[:n])
    return unet.conv_out(unet.conv_act(unet.conv_norm_out(h))).float()
def enc(p):
    if p in cache: return cache[p]
    outs=[]
    # long prompts: split on ' BREAK ' and concatenate 77-token windows
    parts=[]; pooled=None; cur=''
    for piece in p.replace('. ',', ').split(', '):      # pack phrases into 75-token windows so nothing is silently cut off
        t=(cur+', ' if cur else '')+piece
        if len(tk1(t).input_ids)>77: parts.append(cur); cur='oil painting, '+piece
        else: cur=t
    parts.append(cur)
    for part in parts:
        hs=[]
        for tk,te in((tk1,te1),(tk2,te2)):
            ids=tk(part,padding='max_length',max_length=77,truncation=True,return_tensors='pt').input_ids
            o=te(ids,output_hidden_states=True); hs.append(o.hidden_states[-2].float())
            if te is te2 and pooled is None: pooled=o.text_embeds.float()
        outs.append(torch.cat(hs,-1))
    cache[p]=(torch.cat(outs,1).to(bf),pooled.to(bf)); return cache[p]
def match(a,b):
    n=max(a.shape[1],b.shape[1])
    f=lambda x:torch.cat([x]*(n//x.shape[1]+1),1)[:,:n]
    return f(a),f(b)
def encode_img(im):
    x=torch.from_numpy(np.asarray(im.convert('RGB')).astype('float32')/127.5-1).permute(2,0,1)[None]
    return vae32.encode(x).latent_dist.mean.float()*vae.config.scaling_factor
def run(j):
    t=time.time()
    w,h=j.get('w',1344),j.get('h',768); steps=j.get('steps',22); cfg=j.get('cfg',6.0); cut=j.get('cut',.7)
    g=torch.Generator().manual_seed(j.get('seed',1))
    pe,pp=enc(j['prompt']); ne,np_=enc(j['neg']); pe,ne=match(pe,ne)
    ids=torch.tensor([[h,w,0,0,h,w]],dtype=bf)
    sch=DPMSolverMultistepScheduler(beta_start=.00085,beta_end=.012,beta_schedule='scaled_linear',num_train_timesteps=1000,use_karras_sigmas=True,algorithm_type='dpmsolver++',solver_order=2,steps_offset=1,timestep_spacing='trailing')
    sch.set_timesteps(steps); ts=sch.timesteps
    noise=torch.randn((1,4,h//8,w//8),generator=g); z0=None; m=None
    if j.get('init'):
        whole=Image.open(j['init']).convert('RGB'); cr=j.get('crop')   # crop: work on an enlarged detail, then set it back into the canvas
        im=(whole.crop(cr) if cr else whole).resize((w,h),Image.LANCZOS); z0=encode_img(im)
        k=int(round(len(ts)*(1-j.get('strength',.6)))); sch.set_begin_index(k); ts=ts[k:]
        x=sch.add_noise(z0,noise,ts[:1])
        if j.get('mask'):
            mk=Image.open(j['mask']).convert('L'); mk=(mk.resize(whole.size).crop(cr) if cr else mk).resize((w,h)).filter(ImageFilter.GaussianBlur(j.get('feather',12)))
            m=torch.from_numpy(np.asarray(mk.resize((w//8,h//8),Image.BOX)).astype('float32')/255)[None,None]
    else: x=noise*sch.init_noise_sigma
    zr=None
    if j.get('ref'):
        ri=Image.open(j['ref']).convert('RGB')
        if j.get('refbox'): W_,H_=ri.size; a,b_,c_,d_=j['refbox']; ri=ri.crop((int(a*W_),int(b_*H_),int(c_*W_),int(d_*H_)))
        k=(j.get('refpx',.42)*1e6/(ri.width*ri.height))**.5; rw,rh=int(ri.width*k)//64*64,int(ri.height*k)//64*64
        zr=encode_img(ri.resize((rw,rh),Image.LANCZOS)); rids=torch.tensor([[rh,rw,0,0,rh,rw]],dtype=bf); rn=torch.randn(zr.shape,generator=g); re_,rp_=enc(j.get('refprompt','oil painting portrait, 1906'))
    sc_,su_={},{}; sr_={}; warm=int(len(ts)*j.get('warm',.35))
    for i,tt in enumerate(ts):
        full=j.get('fast',True) is False or i<=warm or i==len(ts)-1 or (i-warm)%2==1
        xi=sch.scale_model_input(x,tt).to(bf).to(memory_format=torch.channels_last)
        RefProc.mode='off'
        if zr is not None and full and i<len(ts)*j.get('refend',.85):
            RefProc.mode='write'; cached_unet(sch.scale_model_input(sch.add_noise(zr,rn,ts[i:i+1]),tt).to(bf).to(memory_format=torch.channels_last),tt,re_,rp_,rids,sr_,True); RefProc.mode='read'; RefProc.w=j.get('refw',1.0)
        c=cached_unet(xi,tt,pe,pp,ids,sc_,full); RefProc.mode='off'
        # guidance only while there is real noise left; below that it turns brushwork into wire
        if (float(sch.sigmas[sch.step_index if sch.step_index is not None else (sch.begin_index or 0)])>j.get('cfgmin',.6)) if z0 is not None else i<max(1,len(ts)*cut):
            u=cached_unet(xi,tt,ne,np_,ids,su_,full or 'h' not in su_)
            e=u+cfg*(c-u); r=j.get('rescale',.5); e=e*(r*c.std()/e.std()+1-r)
        else: e=c
        x=sch.step(e,tt,x).prev_sample
        if i%5==0: print('  ',j['name'],i,'/',len(ts),round(time.time()-t),'s',flush=True)
        if m is not None:
            zt=sch.add_noise(z0,noise,ts[i+1:i+2]) if i+1<len(ts) else z0
            x=x*m+zt*(1-m)
    t1=time.time(); y=vae.decode((x/vae.config.scaling_factor).to(bf).to(memory_format=torch.channels_last)).sample.float(); print('  decode',round(time.time()-t1),flush=True)
    out=((y[0].permute(1,2,0).clamp(-1,1)+1)*127.5).round().byte().numpy()
    if m is not None:
        a=np.asarray(mk).astype('float32')[...,None]/255; out=(out*a+np.asarray(im)*(1-a)).round().astype('uint8')
    if j.get('init') and j.get('crop'):
        q=Image.fromarray(out).resize((cr[2]-cr[0],cr[3]-cr[1]),Image.LANCZOS); mm=mk.resize(q.size,Image.BICUBIC) if m is not None else None; whole.paste(q,cr[:2],mm); out=np.asarray(whole)
    Image.fromarray(out).save(f"{O}/{j['name']}.png"); json.dump(j,open(f"{O}/{j['name']}.json",'w'))
while True:
    fs=sorted(glob.glob(Q+'/*.json'))
    if not fs: time.sleep(1); continue
    f=fs[0]
    try: j=json.load(open(f))
    except Exception: time.sleep(.5); continue
    t=time.time()
    try: run(j); print(j['name'],round(time.time()-t),'s',flush=True)
    except Exception as e: print('ERR',j.get('name'),repr(e),flush=True)
    try: os.remove(f)
    except FileNotFoundError: pass
