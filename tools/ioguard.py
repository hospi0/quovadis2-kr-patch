# -*- coding: utf-8 -*-
r"""파일 읽기 작업 순서 지키기(2026-12-29, 실기 제보 «결과 화면 글자가 겹침»).
  · 읽기 작업 0x0600BB94: 단계 0 = 머리를 공용 버퍼 0x060B4000 에 읽기 시작 → 단계 1 = 다 읽혔으면 자기 자리로 복사 → 단계 2 = 그림 자료.
    여러 작업이 함께 돌면 앞 머리를 복사하기 전에 다음 머리가 버퍼를 덮을 수 있음(IF8 자리에 IFF 머리 → 사진 증상).
  · 고침: 작업 처리 함수 상수(0x0600C9E0, 0.BIN 에 하나뿐)를 감싸개로 바꿈. 단계 0 인 작업은 작업 표(0x0608BC04, 128 B × 64)에
    «쓰는 중(+0) · 같은 처리 함수(+4) · 단계(+2) 1» 인 다른 작업이 있으면 이번 프레임은 그냥 돌아감(원래도 파일 칸이 없으면 단계 0 에 머물러 다음 프레임에 다시 함).
    따로 기억하는 값이 없어 장면이 바뀌며 작업이 지워져도 막히지 않음.
  · 자리: 이름 구역(khook NREG)의 남은 꼬리.
"""
import struct
import hook as H
A = H.A; L = H.LOAD
HANDLER = 0x0600BB94; LIT = 0x0600C9E0
TASKS = 0x0608BC04; NTASK = 64                         # 칸 128 B


def code(at):
    a = A(at); W = a.w
    a.L('guard'); W(0x8442, 0x2008); a.br('bf', 'go')            # r0 = 단계(+2) — 0 아니면 원래대로
    a.ld(1, TASKS); a.ld(3, at); W(0xE200 | NTASK)
    a.L('lp'); W(0x3140); a.br('bt', 'nx')                       # 자기 자신
    W(0x6010, 0x2008); a.br('bt', 'nx')                          # 빈 칸
    W(0x5011, 0x3030); a.br('bf', 'nx')                          # 처리 함수(+4) 가 우리 것?
    W(0x8412, 0x8801); a.br('bt', 'wait')                        # 단계 1 = 버퍼 쓰는 중
    a.L('nx'); W(0xE080, 0x3108, 0x4210); a.br('bf', 'lp')       # r1 -= -128
    a.L('go'); a.ld(0, HANDLER); W(0x402B, 0x0009)
    a.L('wait'); W(0x000B, 0x0009)
    return a.build()


def patch(d0, free):
    """free = (시작, 끝) 빈 자리 → (0.BIN, 감싸개 주소)"""
    d = bytearray(d0); at = free[0] + (-free[0] % 4); c = code(at)
    assert at + len(c) <= free[1], ('자리 모자람', hex(at), len(c))
    assert d[at - L:at - L + len(c)] == bytes(len(c)), '빈 자리가 아님'
    assert d.count(struct.pack('>I', HANDLER)) == 1 and struct.unpack_from('>I', d, LIT - L)[0] == HANDLER
    d[at - L:at - L + len(c)] = c; struct.pack_into('>I', d, LIT - L, at)
    return bytes(d), at


def free_area(d0):
    import khook as K
    _, syl = K.table(); _, fa = K.patch_text(d0)
    return fa + 8 * len(syl), K.NREG[1]
