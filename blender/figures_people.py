"""The people of Yukikage: a kit (blender/figures_core.py) that gives many persons from few parts. One command line for everything:
Blender -b --factory-startup -P blender/figures_people.py -- items <item ...>  [then]  show <out.jpg> <columns> <spec ...>      (see figures_show.py)      ... pack -> people.glb
items: foe_a foe_b foe_chief, face_<name>, hair (all the styles), hat_<name>, out_<name>, hands, tool_<name>, all"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run(A):
    i = 0
    while i < len(A):
        cmd = A[i]; j = next((k for k in range(i + 1, len(A)) if A[k] in ('items', 'show', 'pack')), len(A)); R = A[i + 1:j]; i = j
        if cmd == 'items':
            for n in R:
              try:
                if n.startswith('face_'): import figures_faces as FF, figures_core as Q; Q.build(n, FF.parts(n[5:]), (512, 512), ao=.12, strength=.7)
                elif n.startswith('foe_'): import figures_foes as FO; FO.build([n])
                elif n == 'hair' or n.startswith('hat_'): import figures_hair as FH; FH.build([n])
                else: import figures_wear as FW; FW.build([n])
              except Exception: import traceback; print('[fail]', n, *traceback.format_exc().splitlines()[-8:], sep='\n')
        elif cmd == 'show': import figures_show as SW; sys.argv = ['x', '--'] + R; SW.main()
        elif cmd == 'pack': import figures_pack as FP; FP.main(R)


if __name__ == '__main__': run(sys.argv[sys.argv.index('--') + 1:])
