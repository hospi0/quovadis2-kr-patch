# -*- coding: utf-8 -*-
r"""읽기 작업 순서 지키기(ioguard) 흉내기 검산(2026-12-29).
  게임의 작업 처리 함수 0x0600BB94 · 단계 1 복사 0x0600BA52 · 마침 0x0600BB02 를 그대로 돌리고 디스크 라이브러리만 흉내.
  «디스크가 빨라 한 프레임에 밀린 읽기를 모두 끝냄»(fast) / «한 프레임에 하나»(slow) / «늦음» 세 경우에 작업 4개의 머리가 제자리에 가는지.
  원래 코드는 fast 에서 덮여야(재현) 하고, 고친 코드는 모든 경우 맞아야 함.
  python tools/iotest.py
"""
import importlib.util, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import disc, state, ioguard as G
_sp = importlib.util.spec_from_file_location('sim', r'C:\claude\project\gundam-sabakareshi-kr-patch\tools\sh2sim.py')
S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
L = 0x06004000; BUF = 0x060B4000
STAGE0 = 0x0600B8EA; IDX = 0x0600B464
FILES = ['/S1/IUNI.Z', '/S1/IF8.Z', '/S1/IFF.Z', '/S1/MDB.Z']


def lit(d, a): return struct.unpack_from('>I', d, a - L)[0]


def scene(d0, d1, mode, stale=False, order=None):
    h = bytearray(state.ram(os.path.join(ROOT, 'my files', '할일', '미션결과.state2'))['H'])
    for i in range(len(d0)):
        if d0[i] != d1[i]: h[L - 0x06000000 + i] = d1[i]
    m = S.Mem(); m.add(0x06000000, 0x100000, bytes(h)); m.add(0x00200000, 0x100000, bytes(0x100000))
    handler = lit(d1, G.LIT)
    done = {}; queue = []; dest = {}; n = [0]
    for i in range(64 * 128): m.w8(G.TASKS + i, 0)
    heads = []
    slots = order or [0, 1, 2, 3]
    for k, sl in enumerate(slots):
        t = G.TASKS + 128 * sl; m.w8(t, 1); m.w32(t + 4, handler); m.w32(t + 0x44, 0x06000000 + 0xE0000 + 0x1000 * k)
        x = disc.read(FILES[k], 1)[:0x1000]; heads.append(x)
    if stale:                                                          # 빈 칸·다른 함수 칸의 찌꺼기는 막지 않아야 함
        t = G.TASKS + 128 * 20; m.w8(t, 0); m.w8(t + 2, 1); m.w32(t + 4, handler)
        t = G.TASKS + 128 * 21; m.w8(t, 1); m.w8(t + 2, 1); m.w32(t + 4, 0x0600AF10)
    def stage0(r, mm):                                                 # 머리 읽기 요청 → 요청 비트
        k = slots.index((r[4] - G.TASKS) // 128); queue.append(k); done[k] = False; r[0] = 1 << k
    def idx(r, mm): r[0] = (r[4] & 0xFFFF).bit_length() - 1
    TBL = lit(d0, 0x0600BBB8)
    for k in range(8): m.w32(TBL + 8 * k, k)
    def complete(r, mm): r[0] = 1 if done.get(r[4]) else 0
    def fread(r, mm): pass
    calls = {STAGE0: stage0, IDX: idx, lit(d0, 0x0600BBBC): complete, lit(d0, 0x0600BCD8): fread}
    def server():
        c = {'fast': 99, 'slow': 1, 'late': 1 if n[0] % 3 == 0 else 0}[mode]
        while queue and c:
            k = queue.pop(0); c -= 1
            # 머리 표 끝(FFFF)까지만 쓰는 것이 아니라 두 섹터를 통째로 씀
            for i, v in enumerate(heads[k]): m.w8(BUF + i, v)
            done[k] = True
    frames = 0
    for frames in range(1, 60):
        n[0] += 1
        for sl in range(64):
            t = G.TASKS + 128 * sl
            if m.r8(t) and m.r32(t + 4) == handler and m.r8(t + 2) < 2:
                S.run(m, handler, regs=[0, 0, 0, 0, t], calls=calls)
        server()
        if all(m.r8(G.TASKS + 128 * s + 2) == 2 for s in slots): break
    res = []
    for k, x in enumerate(heads):
        e = next(i for i in range(0, len(x), 16) if x[i:i + 2] == b'\xff\xff') + 16
        got = bytes(m.r8(0x060E0000 + 0x1000 * k + i) for i in range(e)); res.append(got == x[:e])
    return res, frames


def main(d1=None):
    sys.stdout.reconfigure(encoding='utf-8')
    d0 = disc.read('/0.BIN', 1)
    if d1 is None:
        import khook
        d1, _ = G.patch(khook.build(d0)[0], G.free_area(d0))
    r, f = scene(d0, d0, 'fast'); print('원래 코드 · 빠른 읽기:', r, '%d프레임' % f); ok = not r[1]     # IF8 이 덮여야 재현
    print('  → 덮어쓰기 재현', ok)
    r, f = scene(d0, d0, 'slow'); print('원래 코드 · 한 프레임에 하나:', r, '%d프레임' % f)
    for mode in ('fast', 'slow', 'late'):
        for stale in (False, True):
            for order in (None, [5, 2, 9, 0]):
                r, f = scene(d0, d1, mode, stale, order); g = all(r) and f < 59; ok &= g
                print('고친 코드 · %s · 찌꺼기 %s · 칸 %s: %s %d프레임 %s' % (mode, stale, order or '차례', r, f, '통과' if g else '실패'))
    print('결과', '통과' if ok else '실패'); return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
