#!/usr/bin/env python3
"""Functional PQC smoke tests using OpenSSL CLI; not a validation tool."""
import argparse, hashlib, json, os, platform, shutil, statistics, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def call(cmd, ok=True):
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    if ok and p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip() or "command failed: " + " ".join(cmd))
    return p

def measure(fn):
    t = time.perf_counter(); fn(); return (time.perf_counter()-t)*1000

def median(xs):
    return round(statistics.median(xs), 3)

def flip(src, dst):
    b = bytearray(src.read_bytes())
    if not b: raise RuntimeError("empty object: " + str(src))
    b[0] ^= 1; dst.write_bytes(b)

def signature_test(openssl, out, algorithm, name, message, context, n):
    d=out/name; d.mkdir(parents=True, exist_ok=True)
    sk=d/"private.pem"; pk=d/"public.pem"; sig=d/"signature.bin"
    key_ms=measure(lambda: call([openssl,"genpkey","-algorithm",algorithm,"-out",str(sk)]))
    call([openssl,"pkey","-in",str(sk),"-pubout","-out",str(pk)])
    sign=[openssl,"pkeyutl","-sign","-inkey",str(sk)]
    verify=[openssl,"pkeyutl","-verify","-pubin","-inkey",str(pk)]
    if context:
        sign += ["-pkeyopt","context-string:"+context]
        verify += ["-pkeyopt","context-string:"+context]
    st=[]; vt=[]
    for i in range(n):
        target=sig if i==0 else d/f"signature-{i}.bin"
        st.append(measure(lambda target=target: call(sign+["-in",str(message),"-out",str(target)])))
        vt.append(measure(lambda target=target: call(verify+["-in",str(message),"-sigfile",str(target)])))
    altered=d/"altered-message.bin"; flip(message,altered)
    if call(verify+["-in",str(altered),"-sigfile",str(sig)],False).returncode==0:
        raise RuntimeError("modified message verified")
    badsig=d/"altered-signature.bin"; flip(sig,badsig)
    if call(verify+["-in",str(message),"-sigfile",str(badsig)],False).returncode==0:
        raise RuntimeError("modified signature verified")
    return {"algorithm":algorithm,"status":"PASS","keygen_ms":round(key_ms,3),
      "sign_ms_median":median(st),"verify_ms_median":median(vt),
      "public_key_pem_bytes":pk.stat().st_size,"private_key_pem_bytes":sk.stat().st_size,
      "signature_bytes":sig.stat().st_size,"valid_signature":"accepted",
      "modified_message":"rejected","modified_signature":"rejected","iterations":n}

def kem_test(openssl,out,n):
    d=out/"ml-kem-768"; d.mkdir(parents=True,exist_ok=True)
    sk=d/"private.pem"; pk=d/"public.pem"
    key_ms=measure(lambda:call([openssl,"genpkey","-algorithm","ML-KEM-768","-out",str(sk)]))
    call([openssl,"pkey","-in",str(sk),"-pubout","-out",str(pk)])
    et=[]; dt=[]; first=None
    for i in range(n):
        ct=d/f"ciphertext-{i}.bin"; a=d/f"sender-{i}.bin"; b=d/f"receiver-{i}.bin"
        et.append(measure(lambda:call([openssl,"pkeyutl","-encap","-inkey",str(pk),"-pubin","-out",str(ct),"-secret",str(a)])))
        dt.append(measure(lambda:call([openssl,"pkeyutl","-decap","-inkey",str(sk),"-in",str(ct),"-secret",str(b)])))
        if a.read_bytes()!=b.read_bytes(): raise RuntimeError("encaps/decaps shared secrets differ")
        if i==0: first=(ct,b)
    bad=d/"tampered-ciphertext.bin"; flip(first[0],bad); badsecret=d/"tampered-secret.bin"
    call([openssl,"pkeyutl","-decap","-inkey",str(sk),"-in",str(bad),"-secret",str(badsecret)])
    if badsecret.read_bytes()==first[1].read_bytes(): raise RuntimeError("tampered ciphertext yielded same secret")
    return {"algorithm":"ML-KEM-768","status":"PASS","keygen_ms":round(key_ms,3),
      "encaps_ms_median":median(et),"decaps_ms_median":median(dt),
      "public_key_pem_bytes":pk.stat().st_size,"private_key_pem_bytes":sk.stat().st_size,
      "ciphertext_bytes":first[0].stat().st_size,"shared_secret_bytes":first[1].stat().st_size,
      "modified_valid_length_ciphertext":"implicit rejection; derived secret differs","iterations":n}

def main():
    p=argparse.ArgumentParser(description="EGOV PQC functional lab")
    p.add_argument("--openssl",default=os.environ.get("OPENSSL","openssl"))
    p.add_argument("--output",type=Path,default=ROOT/"build"/"pqc")
    p.add_argument("--iterations",type=int,default=3)
    a=p.parse_args()
    if not 1<=a.iterations<=30: p.error("--iterations must be 1..30")
    exe=shutil.which(a.openssl)
    if not exe: print("OpenSSL not found",file=sys.stderr); return 2
    out=a.output.resolve(); out.mkdir(parents=True,exist_ok=True)
    msg=out/"message.bin"
    if not msg.exists(): msg.write_bytes(b"EGOV PKI-PQC Week 3 test\nCase: DEMO-PQC-0001\n")
    report={"openssl":call([exe,"version"]).stdout.strip(),"platform":platform.platform(),
      "python":platform.python_version(),"message_sha256":hashlib.sha256(msg.read_bytes()).hexdigest(),
      "iterations":a.iterations,"results":[],"notes":[
      "PEM file sizes are container sizes, not raw FIPS object sizes.",
      "ML-KEM establishes key material but does not authenticate a peer.",
      "Modified valid-length ML-KEM ciphertext uses implicit rejection, not an explicit validity oracle.",
      "Functional tests are not FIPS validation, side-channel assurance or production certification."]}
    tests=[("ML-KEM-768",lambda:kem_test(exe,out,a.iterations)),
      ("ML-DSA-65",lambda:signature_test(exe,out,"ML-DSA-65","ml-dsa-65",msg,"EGOV-PQC-LAB",a.iterations)),
      ("SLH-DSA-SHA2-128s",lambda:signature_test(exe,out,"SLH-DSA-SHA2-128s","slh-dsa-sha2-128s",msg,None,a.iterations))]
    failed=[]
    for name,fn in tests:
        try: report["results"].append(fn())
        except Exception as e:
            failed.append(name+": "+str(e)); report["results"].append({"algorithm":name,"status":"FAIL","error":str(e)})
    report["overall"]="FAIL" if failed else "PASS"; report["failures"]=failed
    dest=out/"results.json"; dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False)); print("Results:",dest)
    return 1 if failed else 0

if __name__=="__main__": raise SystemExit(main())
