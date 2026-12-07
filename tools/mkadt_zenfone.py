#!/usr/bin/env python3
"""A001D 1536MiB window [0x92000000,0xf2000000), top 1MiB panic log.
See docs/ASUS-WRITABLE-BRINGUP.md for the live-DTB/iomem/dmesg exclusions."""
import argparse,copy
from pathlib import Path
import adt,mkadt

def setp(n,k,v):
 n.props=[(a,b,c) for a,b,c in n.props if a!=k];n.props.append((k,0,v))
def child(n,k):return next(c for c in n.children if c.prop('name')==mkadt.cstr(k))
def build(seed,product_adt=mkadt.D22AP_ADT,cpus_count=1,ios26=False):
 assert cpus_count in (1,2,4,8)
 mkadt.PHYS_BASE=0x92000000;mkadt.MEM_SIZE=0x40000000 if ios26 else 0x60000000
 root=mkadt.build(seed=seed,qemu=True,product_adt=product_adt)
 if ios26:
  setp(root,'compatible',b'N104AP\0iPhone12,1\0asus,a001d\0qcom,sdm450\0AppleARM\0')
  setp(root,'model',b'iPhone12,1\0')
  setp(root,'target-type',b'N104\0')
 else:
  setp(root,'compatible',b'D22AP\0iPhone10,3\0asus,a001d\0qcom,sdm450\0AppleARM\0')
 chosen=child(root,'chosen')
 if ios26:
  setp(chosen,'random-seed',seed*4)
 if ios26:
  setp(chosen,'dram-size',mkadt.u64(0x40000000))
  chosen.props=[(a,b,c) for a,b,c in chosen.props if a!='embedded-panic-log-size']
 else:
  setp(chosen,'dram-size',mkadt.u64(0x5ff00000))
  setp(chosen,'embedded-panic-log-size',mkadt.u32(0x100000))
 for name,last in (('wifi0',1),('bluetooth0',2),('ethernet0',3)):
  setp(chosen,f'mac-address-{name}',bytes((0x02,0x5a,0x45,0x4e,0x46,last)))
 setp(child(root,'product'),'artwork-display-gamut',b'sRGB\0')
 if not ios26:
  root.children.append(mkadt.node('pram',[('reg',mkadt.u64(0xf1f00000,0x100000))]))
 for k in ['firmware-version','system-firmware-version']:setp(chosen,k,b'a001d-xnu-ios26\0' if ios26 else b'a001d-xnu-0002\0')
 cpus=child(root,'cpus');cpu=cpus.children[0];cpus.children=[cpu]
 setp(cpu,'compatible',b'arm,cortex-a53\0ARM,v8\0');setp(cpu,'reg',mkadt.u32(0xffffffff)) # Required runtime fixup by shim
 for k in ['cpu-id','cluster-id','cluster-type','cluster-core-id','l2-cache-id','l3-cache-id']:setp(cpu,k,mkadt.u32(0))
 for k in ['timebase-frequency','peripheral-frequency','fixed-frequency']:setp(cpu,k,mkadt.u32(19200000))
 for k in ['clock-frequency','bus-frequency','memory-frequency']:cpu.props=[(a,b,c) for a,b,c in cpu.props if a!=k]
 # Legacy ratio metadata only: preserve upstream pe_identify_machine.c defaults.
 # Actual CPU/bus clocks are UNVERIFIED; these never program a clock register.
 # Omitting them makes that function overwrite its defaults with zero Hz.
 setp(cpu,'clock-frequency',mkadt.u32(400000000))
 setp(cpu,'bus-frequency',mkadt.u32(100000000))
 for logical in range(1,cpus_count):
  sibling=copy.deepcopy(cpu)
  setp(sibling,'name',mkadt.cstr('cpu'+str(logical)));setp(sibling,'state',mkadt.cstr('halted'))
  setp(sibling,'cpu-id',mkadt.u32(logical));setp(sibling,'cluster-core-id',mkadt.u32(logical%4))
  setp(sibling,'cluster-id',mkadt.u32(0));setp(sibling,'l2-cache-id',mkadt.u32(logical//4))
  setp(sibling,'reg',mkadt.u32(0xffffffff-logical));cpus.children.append(sibling)
 arm=child(root,'arm-io');setp(arm,'device_type',b'zenfone-io\0');setp(arm,'compatible',b'qcom,sdm450-io\0arm-io\0')
 soc=0x01000000;setp(arm,'ranges',mkadt.u64(0,soc,0x10000000))
 disp=child(arm,'disp0');wdt=child(arm,'wdt')
 setp(disp,'compatible',mkadt.cstr('asus,a001d-display'))
 setp(disp,'canvas-width',mkadt.u32(1080));setp(disp,'canvas-height',mkadt.u32(2280))
 arm.children=[disp,wdt,mkadt.node('gic',[
 ('compatible',b'arm,cortex-a15-gic\0'),('interrupt-controller',b'master\0'),
 ('virtual-timer-intid',mkadt.u32(20)),('reg',mkadt.u64(0x0b000000-soc,0x1000,0x0b002000-soc,0x1000))])]
 root.children=[n for n in root.children if n.prop('name') not in (b'sweet-fbcon\0',b'sweet-ufs\0')]
 root.children.append(mkadt.node('a5xelte-fbcon',[
 ('reg',mkadt.u64(0x90001000,3240*2280)),('width',mkadt.u32(1080)),('height',mkadt.u32(2280)),('stride',mkadt.u32(3240)),('depth',mkadt.u32(24))]))
 return root
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);ap.add_argument('--seed',type=Path,required=True)
 ap.add_argument('--product-adt',type=Path,default=mkadt.D22AP_ADT)
 ap.add_argument('--cpus',type=int,choices=(1,2,4,8),default=1)
 ap.add_argument('--ios26',action='store_true')
 args=ap.parse_args();seed=args.seed.read_bytes();assert len(seed)==64
 args.output.write_bytes(adt.serialize(build(seed,args.product_adt,args.cpus,args.ios26)));print(args.output)
