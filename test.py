
import pygame
import random
import sys
import math

# 1. 초기화 및 화면 설정
pygame.init()
WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🧙‍♂️ 전설의 수학 마법사 2.0 🧙‍♂️")
clock = pygame.time.Clock()

# 색상 테마 (부드러운 파스텔 및 네온 톤)
BG_TOP = (24, 28, 59)       # 밤하늘 느낌
BG_BOTTOM = (59, 42, 83)
WHITE = (255, 255, 255)
BLACK = (15, 15, 25)
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 128)
GREEN = (46, 204, 113)
RED = (231, 76, 60)

# 폰트 설정
try:
    font = pygame.font.SysFont("malgungothic", 32, bold=True)
    big_font = pygame.font.SysFont("malgungothic", 50, bold=True)
    ui_font = pygame.font.SysFont("malgungothic", 24)
except:
    font = pygame.font.SysFont("arial", 32)
    big_font = pygame.font.SysFont("arial", 50)
    ui_font = pygame.font.SysFont("arial", 24)

# 게임 시스템 변수
score = 0
player_max_hp = 3
player_hp = 3
monster_max_hp = 100
monster_hp = 100
round_num = 1
input_text = ""
game_state = "PLAYING" # PLAYING, SUCCESS, GAMEOVER

# 애니메이션 및 이펙트용 변수
ticks = 0
particles = []  # [{pos: [x,y], vel: [x,y], color: c, size: s, alpha: a}]
magic_balls = [] # [{pos: [x,y], target: [x,y], speed: s}]
damage_texts = [] # [{text: t, pos: [x,y], timer: f}]

# 문제 생성 함수
def generate_question():
    global num1, num2, op, correct_answer
    operators = ['+', '-', '*']
    op = random.choice(operators)
    
    if op == '+':
        num1 = random.randint(10, 50 + round_num * 5)
        num2 = random.randint(10, 50 + round_num * 5)
        correct_answer = num1 + num2
    elif op == '-':
        num1 = random.randint(20, 80 + round_num * 5)
        num2 = random.randint(1, num1 - 1) # 음수 방지
        correct_answer = num1 - num2
    elif op == '*':
        num1 = random.randint(2, 9 + round_num)
        num2 = random.randint(2, 9)
        correct_answer = num1 * num2

generate_question()

# 그라데이션 배경 그리기 함수
def draw_background():
    for y in range(HEIGHT):
        # 상단 색상에서 하단 색상으로 부드럽게 보간
        r = BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * y // HEIGHT
        g = BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * y // HEIGHT
        b = BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * y // HEIGHT
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))
    
    # 바닥 잔디밭 선형 렌더링
    pygame.draw.rect(screen, (34, 40, 49), (0, 500, WIDTH, 150))
    pygame.draw.line(screen, CYAN, (0, 500), (WIDTH, 500), 2)

# 파티클 생성 함수
def create_particles(x, y, color):
    for _ in range(15):
        particles.append({
            "pos": [x, y],
            "vel": [random.uniform(-4, 4), random.uniform(-7, 2)],
            "color": color,
            "size": random.randint(4, 8),
            "life": 25
        })

# 2. 메인 루프
running = True
while running:
    ticks += 1
    draw_background()

    # 이벤트 처리
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN and game_state == "PLAYING":
            if event.key == pygame.K_RETURN:
                if input_text != "":
                    try:
                        user_ans = int(input_text)
                        if user_ans == correct_answer:
                            # 정답: 마법 구체 발사 및 몬스터 데미지
                            magic_balls.append({"pos": [200, 380], "target": [680, 350], "speed": 15})
                            damage_amount = 20
                            monster_hp -= damage_amount
                            score += 15
                            damage_texts.append({"text": f"-{damage_amount}", "pos": [680, 280], "timer": 30, "color": CYAN})
                        else:
                            # 오답: 플레이어 피격
                            player_hp -= 1
                            damage_texts.append({"text": "정답 실패!", "pos": [200, 280], "timer": 30, "color": RED})
                            create_particles(200, 380, RED)
                        
                        # 상태 체크
                        if monster_hp <= 0:
                            round_num += 1
                            if round_num > 3: # 3라운드 클리어 시 승리
                                game_state = "SUCCESS"
                            else:
                                monster_hp = monster_max_hp
                                generate_question()
                        elif player_hp <= 0:
                            game_state = "GAMEOVER"
                        else:
                            if user_ans == correct_answer: # 맞혔을 때만 다음 문제로
                                generate_question()
                                
                        input_text = ""
                    except ValueError:
                        input_text = ""
            elif event.key == pygame.K_BACKSPACE:
                input_text = input_text[:-1]
            else:
                if event.unicode.isdigit() or (event.unicode == '-' and len(input_text) == 0):
                    input_text += event.unicode

    # --- 실시간 연산 및 애니메이션 ---
    
    # 1. 플레이어 애니메이션 (위아래로 부드럽게 둥둥 뜸)
    player_bobbing = math.sin(ticks * 0.1) * 8
    p_x, p_y = 200, 380 + player_bobbing
    
    # 2. 몬스터 애니메이션 (호흡하듯 크기가 미세하게 변함)
    monster_scale = math.sin(ticks * 0.07) * 5
    m_x, m_y = 680, 350
    
    # --- 그래픽 그리기 (고퀄리티 레이어) ---
    
    if game_state == "PLAYING":
        # 🧙‍♂️ 플레이어 그리기 (네온 스타일 마법사)
        pygame.draw.polygon(screen, MAGENTA, [(p_x-40, p_y+60), (p_x, p_y-40), (p_x+40, p_y+60)])
        pygame.draw.circle(screen, WHITE, (p_x, p_y-40), 20)
        # 마법 지팡이
        pygame.draw.line(screen, GOLD, (p_x+30, p_y+40), (p_x+50, p_y-30), 4)
        pygame.draw.circle(screen, CYAN, (p_x+50, p_y-30), 10 + int(math.sin(ticks*0.2)*3)) # 지팡이 보석 발광 효과
        
        # 👾 보스 몬스터 그리기 (가디언 로봇 형태)
        m_radius = 50 + int(monster_scale)
        pygame.draw.circle(screen, BLACK, (m_x, m_y), m_radius)
        pygame.draw.circle(screen, RED, (m_x, m_y), m_radius - 6, 4)
        # 오라 효과
        pygame.draw.circle(screen, RED, (m_x, m_y), m_radius + 10, 1)
        # 몬스터 눈 (네온 안광)
        pygame.draw.line(screen, RED, (m_x-20, m_y-10), (m_x+20, m_y-10), 6)

        # 🔮 마법 구체 이동 및 렌더링
        for ball in magic_balls[:]:
            dx = ball["target"][0] - ball["pos"][0]
            dy = ball["target"][1] - ball["pos"][1]
            dist = math.hypot(dx, dy)
            if dist < ball["speed"]:
                create_particles(ball["target"][0], ball["target"][1], CYAN)
                magic_balls.remove(ball)
            else:
                ball["pos"][0] += (dx / dist) * ball["speed"]
                ball["pos"][1] += (dy / dist) * ball["speed"]
                pygame.draw.circle(screen, CYAN, (int(ball["pos"][0]), int(ball["pos"][1])), 14)
                pygame.draw.circle(screen, WHITE, (int(ball["pos"][0]), int(ball["pos"][1])), 6)

        # ✨ 파티클 시스템 처리
        for p in particles[:]:
            p["pos"][0] += p["vel"][0]
            p["pos"][1] += p["vel"][1]
            p["life"] -= 1
            if p["life"] <= 0:
                particles.remove(p)
            else:
                # 시간에 따라 크기가 작아짐
                size = max(1, int(p["size"] * (p["life"] / 25)))
                pygame.draw.circle(screen, p["color"], (int(p["pos"][0]), int(p["pos"][1])), size)

        # 🔢 데미지 텍스트 팝업 효과
        for dt in damage_texts[:]:
            dt["pos"][1] -= 1 # 위로 스르륵 올라감
            dt["timer"] -= 1
            d_text = font.render(dt["text"], True, dt["color"])
            screen.blit(d_text, dt["pos"])
            if dt["timer"] <= 0:
                damage_texts.remove(dt)

        # 📊 게이머 감성의 UI (체력바 및 정보창)
        # 플레이어 하트
        hp_text = font.render(f"PLAYER HP: {'❤️ ' * player_hp}", True, WHITE)
        screen.blit(hp_text, (50, 40))
        
        # 몬스터 HP BAR (상용 RPG 게임 스타일)
        pygame.draw.rect(screen, (50, 50, 50), (530, 45, 320, 25), border_radius=5)
        current_bar_width = int(320 * (monster_hp / monster_max_hp))
        if current_bar_width > 0:
            pygame.draw.rect(screen, RED, (530, 45, current_bar_width, 25), border_radius=5)
        pygame.draw.rect(screen, WHITE, (530, 45, 320, 25), 2, border_radius=5)
        m_label = ui_font.render(f"BOSS BOSS (Lv.{round_num})", True, WHITE)
        screen.blit(m_label, (530, 15))

        # 🌟 중앙 스코어 보드
        score_text = ui_font.render(f"SCORE: {score}", True, GOLD)
        screen.blit(score_text, (410, 20))

        # 📝 칠판 형태의 문제 UI 창
        pygame.draw.rect(screen, (32, 36, 42), (200, 130, 500, 130), border_radius=20)
        pygame.draw.rect(screen, CYAN, (200, 130, 500, 130), 3, border_radius=20)
        
        q_display = big_font.render(f"{num1} {op} {num2} = ?", True, WHITE)
        screen.blit(q_display, (340, 160))

        # ⌨️ 하단 입력 인터페이스
        pygame.draw.rect(screen, (20, 24, 33), (250, 530, 400, 60), border_radius=10)
        input_label = font.render("정답 입력:", True, WHITE)
        screen.blit(input_label, (280, 540))
        
        input_display = big_font.render(input_text, True, GOLD)
        screen.blit(input_display, (450, 530))

    # --- 엔딩 화면 ---
    elif game_state == "SUCCESS":
        res_title = big_font.render("🏆 전설의 대마법사 등극 🏆", True, GOLD)
        res_sub = font.render(f"최종 스코어: {score}점 점수를 획득했습니다!", True, WHITE)
        screen.blit(res_title, (180, 250))
        screen.blit(res_sub, (230, 340))
        
    elif game_state == "GAMEOVER":
        res_title = big_font.render("💀 미션 실패 💀", True, RED)
        res_sub = font.render("수학의 장벽을 넘지 못했습니다. 다시 시도하세요!", True, WHITE)
        screen.blit(res_title, (320, 250))
        screen.blit(res_sub, (210, 340))

    pygame.display.flip()
    clock.tick(60) # 60 FPS로 부드러운 화면 전환