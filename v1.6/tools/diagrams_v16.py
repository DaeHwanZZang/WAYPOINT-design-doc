"""v1.6 추가 다이어그램 — 2026-11-26 커밋 반영 (AMR-fms v0.2.0).

- zone_route : ZonePlanner.route 흐름 (0.25 m 거친 격자 최단 경로 → 지나는 존 → gate 선택 / 경로 점 대기·퇴장)
- zone_queue : gate 대기열 (줄 끝 → 대기 node → 존 → 출구), 1.5 m 통과 허가
- wait_seg   : 대기 구간 이벤트 (traffic.wait phase → at_wait → reserve.queued_s → release.held_s) = 혼잡 예측 라벨
명세는 AMR-fms 커밋 ef4de60·eb90f4f·64c460f 기준이다. 주황 = 이번 개발.
"""
from diagrams import BLUE, GREEN, INK, ORANGE, PURPLE, RED, SUB, boxes


def v16():
    d = {}
    d["zone_route"] = boxes("ZonePlanner.route(start, goal) — 흰 픽셀 위 최단 경로가 지나는 존만 본다 (v0.2.0)", {
        "s": (170, 22, 0, 0, "", INK, "start"),
        "pr": (20, 45, 300, 64, "준비 (맵 버전·로봇 크기마다 1번, 캐시)\nFREE 격자를 로봇 반폭으로 팽창 − 등록 장애물\n→ 0.25 m 칸으로 묶음 (칸 안 FREE 1개면 열림)", BLUE),
        "pa": (20, 140, 300, 64, "path(origin, goal)\n거친 격자 A* 1번 (8방향, 모서리 끼어들기 금지)\n경로 점 = 칸 안 주행 가능 정밀 픽셀", BLUE),
        "sp": (20, 235, 300, 64, "_spans(경로)\n맵 해상도 간격으로 따라가며 들어가는 존 구간\n(gate 존: 외접원+0.1 m · 노드 없는 존: +0.12 m)", BLUE),
        "ov": (20, 330, 300, 50, "두 존에 동시에 걸침?", ORANGE, "diamond"),
        "er": (20, 420, 300, 50, "TrafficError → RouteBlocked\n(robot_specific 이면 다른 로봇으로 재시도)", RED),
        "k": (380, 235, 280, 50, "다음 존 구간 z (경로 순서)", INK),
        "gz": (380, 320, 280, 56, "z 에 gate 가 있고 출발·목적지가\nz 안(차체 여유 포함)이 아닌가?", ORANGE, "diamond"),
        "pg": (380, 410, 280, 64, "_pick_gate: 진행 방향과 같은 gate 중\n대기·출구 node 가 주행 가능하고 다른 존과\n안 겹치며 진입·퇴장 점에 가장 가까운 것", BLUE),
        "rs": (380, 500, 280, 50, "crossings += (z, gate)\norigin = gate.exit 로 경로 다시 구함", BLUE),
        "au": (710, 320, 270, 76, "노드 없는 존처럼 다룸 (AutomaticGate)\n대기 = 존 직전 경로 꼭짓점 · 퇴장 = 직후\n출발이 안이면 대기 없음 · 목적지가 안이면 퇴장 없음", BLUE),
        "gp": (710, 420, 270, 64, "앞뒤 존 사이에 꼭짓점이 없으면\n사이 구간 가운데 점 (양쪽 여유 밖)\n그것도 없으면 TrafficError", BLUE),
        "nx": (710, 235, 270, 50, "남은 존 없음 → crossings 반환", GREEN, "round"),
    }, [("s", "pr", ""), ("pr", "pa", ""), ("pa", "sp", ""), ("sp", "ov", ""), ("ov", "er", "예"), ("ov", "k", "아니오", None, None, [(362, 355), (362, 260)]),
        ("k", "gz", ""), ("gz", "pg", "예"), ("gz", "au", "아니오"), ("pg", "rs", ""),
        ("rs", "pa", "다시 탐색", BLUE, "dash", [(343, 525), (343, 172)]), ("au", "gp", ""),
        ("gp", "k", "다음 존", None, None, [(845, 505), (995, 505), (995, 210), (520, 210)]), ("k", "nx", "없음")],
        width=1000, height=570, legend=[(BLUE, "구현 (v0.2.0)"), (ORANGE, "판정"), (RED, "실패")])

    d["zone_queue"] = boxes("gate 대기열 — 줄 끝 → 대기 node → 존 → 출구 (gates[].queue, 자동문 queue_a·queue_b)", {
        "q3": (20, 70, 120, 56, "줄 끝 (queue[2])\n4번째 자리", BLUE),
        "q2": (165, 70, 120, 56, "queue[1]\n3번째 자리", BLUE),
        "q1": (310, 70, 120, 56, "queue[0]\n2번째 자리", BLUE),
        "w": (455, 70, 120, 56, "대기 node\n맨 앞 자리", ORANGE),
        "z": (600, 50, 190, 96, "점유 존\n(한 대씩)", RED, "group"),
        "zz": (615, 80, 160, 46, "zone 예약 보유 로봇", RED),
        "e": (815, 70, 150, 56, "출구 node\n→ 다음 구간", GREEN),
        "r1": (20, 190, 470, 110, "자리 규칙 (TrafficController._queue_step)\n· 새 로봇은 맨 뒤 로봇의 바로 뒷자리 (선입선출)\n· 지나가는 자리도 함께 예약, 차체가 벗어나면 해제\n· 앞이 비면 한 칸씩 당김, 맨 앞은 앞 로봇이 존을 나가야 빔\n· 자리가 다 차면 줄 끝 직전 node 에서 '대기열 가득 참'", BLUE),
        "r2": (520, 190, 445, 110, "진입 규칙\n· 줄 맨 앞 로봇이 대기 node 1.5 m 안(PASS_THROUGH)이고\n  존·출구 공간이 비면 → 서지 않고 존까지 허가\n· 여러 방향 줄은 맨 앞에 먼저 도착한 로봇부터\n· 자리 간격 ≥ 0.8 m (실제로는 로봇 길이 + 0.3 m)", BLUE),
        "nt": (20, 320, 945, 46, "대기 이유 문자열: '대기열 N번째 자리 대기' · '대기열 가득 참' · '대기열 진입 순서 대기' → wait-for 그래프에 '바로 앞 로봇을 기다림' 간선으로 들어간다 (6.6.4)", SUB, "dash"),
    }, [("q3", "q2", ""), ("q2", "q1", ""), ("q1", "w", ""), ("w", "zz", "허가"), ("zz", "e", "출구 통과")],
        width=985, height=385)

    d["wait_seg"] = boxes("대기 구간 기록 — 한 작업이 존 하나를 지날 때 남는 이벤트 (eb90f4f, 혼잡 예측 라벨)", {
        "as": (20, 40, 160, 60, "job.assigned\nsnapshot{zones[]…}", PURPLE),
        "ap": (210, 40, 170, 60, "traffic.wait\nphase=approach\n(대기 node 로 주행)", BLUE),
        "aw": (410, 40, 170, 60, "traffic.at_wait\napproach_s, zone_busy", BLUE),
        "wa": (610, 40, 170, 60, "traffic.wait\nphase=at_wait\n(대기 node 정지)", BLUE),
        "rv": (810, 40, 170, 60, "traffic.reserve (zone)\nqueued_s", GREEN),
        "rl": (810, 160, 170, 60, "traffic.release\nheld_s (존 통과 시간)", GREEN),
        "we": (410, 160, 370, 60, "traffic.wait_end — seconds, outcome\n(next · clear · reorder · stage · success/failed/canceled)", BLUE),
        "lb": (20, 250, 960, 84, "라벨: 존 대기 = reserve.queued_s (대기 node 도착 → 진입 허가)\n특징: job.assigned.snapshot.zones[] — queue_len · queue_len_dir · reserved_ahead · occupied · occ_elapsed_s · entries_1m/3m · avg_pass_s\n구간은 이유·존·gate·단계 중 하나가 바뀌면 끊고 새로 연다 · KPI 교통 대기 평균은 approach 구간 제외 · 11/26 이전 기록은 학습 제외", SUB, "dash"),
    }, [("as", "ap", ""), ("ap", "aw", ""), ("aw", "wa", ""), ("wa", "rv", "허가"), ("rv", "rl", "출구 통과·차체 이탈"),
        ("wa", "we", "구간 종료", None, "dash"), ("ap", "we", "", None, "dash", [(295, 190)])],
        width=1000, height=380, legend=[(PURPLE, "배정"), (BLUE, "대기 구간"), (GREEN, "허가·해제")])
    return d
