# parallax well
# 설명이랑 조작법은 README.md 에 있음

import pygame
import math, random, sys
import os

pygame.init()
W = 1280
H = 720
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("parallax well")
clock = pygame.time.Clock()

SCALE = 400
EYED = 1.5    # 숫자 키우면 원근감이 더 세짐
EYE = 2       # 카메라 바로 앞 평면
sight = 40    # 이거보다 먼 건 안그림

HW = 1.6      # 갱도 가로 절반 (게이트 판 크기)
HH = 0.9      # 갱도 세로 절반

WALLN = 14    # 벽 꼭지점 개수
wallA = []
wallR = []
for i in range(WALLN):
    wallA.append(i * (2 * math.pi / WALLN) + random.uniform(-0.15, 0.15))
    wallR.append(random.uniform(3.2, 4.0))

wallRidge = []
step = WALLN // 6
for i in range(6):
    wallRidge.append((i * step) % WALLN)

def wallPoint(j):
    a = wallA[j]
    r = wallR[j]
    return math.cos(a) * r, math.sin(a) * r

def ringZ(i):
    # 2.4 균등 대신 사인파 두개 섞어서 간격을 울렁거리게 함
    return i * 2.4 + math.sin(i * 0.9) * 0.6 + math.sin(i * 0.37) * 0.3

def ringBright(i):
    # i % 4 처럼 딱 떨어지는 규칙 말고 불규칙하게
    v = math.sin(i * 1.7) + math.sin(i * 0.53)
    return v > 1.1

def fog(d):
    v = 1 - d
    if v < 0:
        v = 0
    if v > 1:
        v = 1
    return v

def gray(v):
    v = int(v)
    if v < 0:
        v = 0
    if v > 255:
        v = 255
    return (v, v, v)

camz = 0.0
speed = 6.0   # 앞으로 가는 속도

eyex = 0.0
eyey = 0.0

# 게이트(판): [0 z, 1 구멍 x, 2 구멍 y, 3 구멍 반지름]
plates = []
nextz = 20.0      # 다음 게이트가 생길 z
GAP = 8.0         # 게이트 사이 간격
HOLE_R = 0.45     # 구멍 반지름

def proj(px, py, pz):
    d = pz - camz
    if d < 0.1:
        d = 0.1
    sx = W / 2 + SCALE * (eyex + (px - eyex) * EYED / d)
    sy = H / 2 + SCALE * (eyey + (py - eyey) * EYED / d)
    return sx, sy

def spawnPlate():
    # 구멍이 판 밖으로 안 나가게 범위를 줄여서 뽑음
    global nextz
    hx = random.uniform(-HW + HOLE_R + 0.1, HW - HOLE_R - 0.1)
    hy = random.uniform(-HH + HOLE_R + 0.1, HH - HOLE_R - 0.1)
    plates.append([nextz, hx, hy, HOLE_R])
    nextz += GAP

def drawPlate(p):
    d = p[0] - camz
    if d > sight or d < 0.4:
        return
    c = 255 * fog(d / sight)
    col = gray(c)
    wd = 1
    if d < 8:
        wd = 2
    if d < 3:
        wd = 3

    # 판 테두리
    x1, y1 = proj(-HW, -HH, p[0])
    x2, y2 = proj(HW, HH, p[0])
    pygame.draw.rect(screen, col, (x1, y1, x2 - x1, y2 - y1), 1)

    # 구멍
    sx, sy = proj(p[1], p[2], p[0])
    rad = p[3] * SCALE * EYED / d
    if rad < 1 or rad > 3000:
        return

    # 모서리 -> 구멍 선. 이거 없으면 판인지 모르겠음
    for cx, cy in [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]:
        dx = sx - cx
        dy = sy - cy
        L = math.sqrt(dx * dx + dy * dy)
        if L > rad:
            pygame.draw.line(screen, gray(c * 0.45), (cx, cy),
                             (sx - dx / L * rad, sy - dy / L * rad))

    pygame.draw.circle(screen, col, (int(sx), int(sy)), int(rad), wd)

running = True
while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            running = False

    mx, my = pygame.mouse.get_pos()
    eyex = (mx - W / 2) / (W / 2)
    eyey = (my - H / 2) / (H / 2)

    camz += speed / 60

    # 게이트 생성: 시야 끝까지 미리 만들어 둠
    while nextz < camz + sight + 2:
        spawnPlate()
    # 지나간 게이트 정리
    plates = [p for p in plates if p[0] > camz + 0.4]

    screen.fill((0, 0, 0))

    # 암벽 결 - 꼭지점 몇개만 길게 이어서 그림. 전부 이으면 격자판처럼 보임
    for j in wallRidge:
        px, py = wallPoint(j)
        a = proj(px, py, camz + EYE)
        b = proj(px, py, camz + sight)
        pygame.draw.line(screen, (55, 55, 55), a, b)

    # 암벽 테두리 - 울퉁불퉁한 다각형. 간격도 불규칙
    ri = int((camz + sight) / 2.4) + 4
    while ringZ(ri) > camz + EYE:
        z = ringZ(ri)
        d = z - camz
        if d < sight:
            c = 150 * fog(d / sight)
            if ringBright(ri):
                c = c + 70 * fog(d / sight)
            poly = []
            for j in range(WALLN):
                px, py = wallPoint(j)
                poly.append(proj(px, py, z))
            pygame.draw.lines(screen, gray(c), True, poly, 1)
        ri -= 1

    # 게이트. 먼거부터 그려야 가까운 게 위에 덮임
    for p in sorted(plates, key=lambda q: -q[0]):
        drawPlate(p)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()