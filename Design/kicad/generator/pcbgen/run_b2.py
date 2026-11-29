import json, sys, time
sys.path.insert(0, '/home/claude/pcbgen')
import route_board
u = json.load(open('/home/claude/schgen/uuids.json'))
t = time.time()
b, st = route_board.run(out='routed.kicad_pcb', uuids=u)
print('fails', st['fails'], 'time', round(time.time() - t))
