#!/usr/bin/env python3
"""
Legt aus den Regionsdateien einen kompletten Minecraft-Weltordner an (Java Edition 1.21.1):
level.dat mit Void-Generator (ausserhalb der erzeugten Chunks entsteht nichts), Spawn, Weltgrenze.
Aufruf:
    python welt_anlegen.py Weltordner SpawnX SpawnY SpawnZ Grenzmitte_X Grenzmitte_Z Grenzgroesse [Name]
Die Regionsdateien muessen schon in Weltordner/region liegen.
"""
import glob
import gzip, os, struct, sys, time

def _s(t):
    b = t.encode('utf-8'); return struct.pack('>H', len(b)) + b
def t_byte(n, v): return b'\x01' + _s(n) + struct.pack('>b', v)
def t_int(n, v): return b'\x03' + _s(n) + struct.pack('>i', v)
def t_long(n, v): return b'\x04' + _s(n) + struct.pack('>q', v)
def t_float(n, v): return b'\x05' + _s(n) + struct.pack('>f', v)
def t_double(n, v): return b'\x06' + _s(n) + struct.pack('>d', v)
def t_str(n, v): return b'\x08' + _s(n) + _s(v)
def t_comp(n, body): return b'\x0a' + _s(n) + body + b'\x00'
def t_list_str(n, items): return b'\x09' + _s(n) + b'\x08' + struct.pack('>i', len(items)) + b''.join(_s(i) for i in items)
def t_list_comp(n, bodies): return b'\x09' + _s(n) + (b'\x0a' if bodies else b'\x00') + struct.pack('>i', len(bodies)) + b''.join(b + b'\x00' for b in bodies)

def level_dat(name, sx, sy, sz, bx, bz, bsize, seed=20261214):
    now = int(time.time() * 1000)
    overworld = t_comp('minecraft:overworld',
        t_str('type', 'minecraft:overworld') +
        t_comp('generator',
            t_str('type', 'minecraft:flat') +
            t_comp('settings',
                t_str('biome', 'minecraft:the_void') + t_byte('features', 0) + t_byte('lakes', 0) +
                t_list_comp('layers', []) + t_list_str('structure_overrides', []))))
    nether = t_comp('minecraft:the_nether',
        t_str('type', 'minecraft:the_nether') +
        t_comp('generator', t_str('type', 'minecraft:noise') + t_str('settings', 'minecraft:nether') +
               t_comp('biome_source', t_str('type', 'minecraft:multi_noise') + t_str('preset', 'minecraft:nether'))))
    end = t_comp('minecraft:the_end',
        t_str('type', 'minecraft:the_end') +
        t_comp('generator', t_str('type', 'minecraft:noise') + t_str('settings', 'minecraft:end') +
               t_comp('biome_source', t_str('type', 'minecraft:the_end'))))
    wgs = (t_byte('bonus_chest', 0) + t_long('seed', seed) + t_byte('generate_features', 0) +
           t_comp('dimensions', overworld + nether + end))
    data = (t_byte('allowCommands', 1) +
            t_double('BorderCenterX', bx) + t_double('BorderCenterZ', bz) + t_double('BorderDamagePerBlock', 0.2) +
            t_double('BorderSize', bsize) + t_double('BorderSafeZone', 5.0) + t_double('BorderSizeLerpTarget', bsize) +
            t_long('BorderSizeLerpTime', 0) + t_double('BorderWarningBlocks', 5.0) + t_double('BorderWarningTime', 15.0) +
            t_int('clearWeatherTime', 0) + t_int('DataVersion', 3955) + t_long('DayTime', 1000) +
            t_comp('DataPacks', t_list_str('Disabled', []) + t_list_str('Enabled', ['vanilla'])) +
            t_byte('Difficulty', 2) + t_byte('DifficultyLocked', 0) + t_comp('GameRules', b'') + t_int('GameType', 0) +
            t_byte('hardcore', 0) + t_byte('initialized', 1) + t_long('LastPlayed', now) + t_str('LevelName', name) +
            t_byte('raining', 0) + t_int('rainTime', 100000) + t_byte('thundering', 0) + t_int('thunderTime', 100000) +
            t_float('SpawnAngle', 0.0) + t_int('SpawnX', sx) + t_int('SpawnY', sy) + t_int('SpawnZ', sz) +
            t_long('Time', 0) + t_int('version', 19133) +
            t_comp('Version', t_int('Id', 3955) + t_str('Name', '1.21.1') + t_str('Series', 'main') + t_byte('Snapshot', 0)) +
            t_byte('WasModded', 0) + t_int('WanderingTraderSpawnChance', 25) + t_int('WanderingTraderSpawnDelay', 24000) +
            t_comp('WorldGenSettings', wgs))
    return gzip.compress(b'\x0a' + _s('') + t_comp('Data', data) + b'\x00', 6)

if __name__ == '__main__':
    d = sys.argv[1]
    sx, sy, sz = (int(a) for a in sys.argv[2:5])
    bx, bz, bs = (float(a) for a in sys.argv[5:8])
    name = sys.argv[8] if len(sys.argv) > 8 else os.path.basename(os.path.abspath(d))
    os.makedirs(os.path.join(d, 'region'), exist_ok=True)
    open(os.path.join(d, 'level.dat'), 'wb').write(level_dat(name, sx, sy, sz, bx, bz, bs))
    print('level.dat geschrieben:', os.path.join(d, 'level.dat'))

    if glob.glob(os.path.join(d, 'region', '*.mca')):          # Abnahmepruefung bei jeder Welt
        import pruefe_welt
        if pruefe_welt.pruefe(d):
            sys.exit('Abnahmepruefung NICHT bestanden: Welt nicht als fertig liefern.')
