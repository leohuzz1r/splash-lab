"""Rebuild the three selected examples with the provided external solver."""
from experiment import *
def detail(folder):
    p,rows=inputs(folder);compile_solver(folder)
    archive=list(csv.DictReader(open('results.csv')))
    for case,ns in [(66,[0,1,2]),(95,[0,1]),(145,[0,1])]:
        for n in ns:
            i=(case-1)*3+n
            a=evaluate(p,rows[i],save=True)
            for key in ['hit','first_step','water_peak','peak','max_contacts','snapshot','min_gap']:
                assert float(archive[i][key])==a[key],('Rebuild varies with compiler. Use the supplied data.',key)
            print(case,a['sheets'],a['water_peak'],a['first_step'])
if __name__=='__main__':detail(Path(sys.argv[1]))
