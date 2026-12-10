import argparse,json
from archimate_ai.core import create_draft

def main():
    p=argparse.ArgumentParser(description="Create an illustrative infrastructure design draft.")
    p.add_argument("--workload",required=True)
    p.add_argument("--vms",type=int,default=0)
    p.add_argument("--vcpu-per-vm",type=int,default=4)
    p.add_argument("--ram-gb-per-vm",type=int,default=16)
    p.add_argument("--data-tb",type=float,default=0)
    p.add_argument("--growth-percent",type=float,default=30)
    a=p.parse_args()
    result=create_draft(a.workload,a.vms,a.vcpu_per_vm,a.ram_gb_per_vm,a.data_tb,a.growth_percent)
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
