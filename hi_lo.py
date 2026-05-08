import pygame
import sys
import random
import json
import os

# ── Init ──────────────────────────────────────────────────────────────────────
pygame.init()

W, H = 900, 640
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Hi-Lo Card Game")
clock = pygame.time.Clock()

BALANCE_FILE    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "player_balance.json")
STARTING_BALANCE = 1000

# ── Colours ───────────────────────────────────────────────────────────────────
FELT       = (34,  85,  34)
FELT_DARK  = (22,  60,  22)
CARD_WHITE = (255, 252, 240)
CARD_SHADOW= (20,  50,  20)
RED_SUIT   = (196,  30,  30)
BLACK_SUIT = (20,   20,  20)
GOLD       = (220, 180,  50)
GOLD_DIM   = (160, 130,  35)
WHITE      = (255, 255, 255)
GREY_LIGHT = (200, 200, 200)
GREY_DIM   = (110, 110, 110)
HEART_RED  = (220,  40,  40)
WIN_GREEN  = ( 60, 210,  80)
LOSS_RED   = (220,  60,  60)
UI_PANEL   = ( 25,  65,  25)
BTN_GREEN  = ( 50, 140,  50)
BTN_RED    = (180,  50,  50)
BTN_GOLD   = (150, 110,  25)
BTN_GREY   = ( 75,  75,  75)
HOV_GREEN  = ( 70, 170,  70)
HOV_RED    = (210,  70,  70)
HOV_GOLD   = (185, 145,  40)
HOV_GREY   = (105, 105, 105)
AMBER      = (230, 150,  20)

# ── Fonts ─────────────────────────────────────────────────────────────────────
F_HUGE  = pygame.font.SysFont("segoeui",  72, bold=True)
F_BIG   = pygame.font.SysFont("segoeui",  48, bold=True)
F_MED   = pygame.font.SysFont("segoeui",  30, bold=True)
F_SMALL = pygame.font.SysFont("segoeui",  22)
F_TINY  = pygame.font.SysFont("segoeui",  17)

# ── Card data ─────────────────────────────────────────────────────────────────
RANKS    = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
SUITS    = ["\u2660","\u2665","\u2666","\u2663"]   # spade heart diamond club
RANK_VAL = {r: i for i, r in enumerate(RANKS)}

def make_deck():
    return [(r, s) for r in RANKS for s in SUITS]

def suit_color(s):
    return RED_SUIT if s in ("\u2665","\u2666") else BLACK_SUIT

# ── Balance I/O ───────────────────────────────────────────────────────────────
def load_balance():
    if os.path.exists(BALANCE_FILE):
        try:
            with open(BALANCE_FILE) as f:
                return int(json.load(f).get("balance", STARTING_BALANCE))
        except Exception:
            pass
    return STARTING_BALANCE

def save_balance(bal: int):
    with open(BALANCE_FILE, "w") as f:
        json.dump({"balance": bal}, f, indent=2)

# ── Drawing helpers ───────────────────────────────────────────────────────────
def rrect(surf, color, rect, r=12, bw=0, bc=None):
    pygame.draw.rect(surf, color, rect, border_radius=r)
    if bw and bc:
        pygame.draw.rect(surf, bc, rect, width=bw, border_radius=r)

def tc(surf, txt, font, color, cx, cy):
    s = font.render(str(txt), True, color)
    surf.blit(s, (cx - s.get_width()//2, cy - s.get_height()//2))

def tl(surf, txt, font, color, x, cy):
    s = font.render(str(txt), True, color)
    surf.blit(s, (x, cy - s.get_height()//2))

def tr(surf, txt, font, color, rx, cy):
    s = font.render(str(txt), True, color)
    surf.blit(s, (rx - s.get_width(), cy - s.get_height()//2))

def draw_bg(surf):
    surf.fill(FELT)
    for i in range(18):
        a = int(80*(1-i/18))
        s = pygame.Surface((W,H), pygame.SRCALPHA)
        pygame.draw.rect(s, (*FELT_DARK, a), (i,i,W-2*i,H-2*i))
        surf.blit(s, (0,0))

# ── Card renderer ─────────────────────────────────────────────────────────────
CW, CH = 130, 190

def draw_card(surf, card, cx, cy, scale=1.0, alpha=255):
    w = int(CW*scale); h = int(CH*scale)
    x = cx-w//2;       y = cy-h//2
    r = int(12*scale)
    sh = pygame.Surface((w+6,h+6), pygame.SRCALPHA)
    pygame.draw.rect(sh, (*CARD_SHADOW,120), (3,3,w,h), border_radius=r)
    surf.blit(sh, (x-1,y+2))
    body = pygame.Surface((w,h), pygame.SRCALPHA)
    body.set_alpha(alpha)
    pygame.draw.rect(body, CARD_WHITE, (0,0,w,h), border_radius=r)
    pygame.draw.rect(body, (180,175,160), (0,0,w,h), width=2, border_radius=r)
    rank, suit = card
    col = suit_color(suit)
    fs  = max(14, int(22*scale))
    fn  = pygame.font.SysFont("segoeui",       fs, bold=True)
    fns = pygame.font.SysFont("segoeuisymbol", fs)
    trk = fn.render(rank, True, col)
    tsu = fns.render(suit, True, col)
    body.blit(trk, (6,4))
    body.blit(tsu, (6, 4+trk.get_height()))
    body.blit(pygame.transform.rotate(trk,180),
              (w-pygame.transform.rotate(trk,180).get_width()-6,
               h-pygame.transform.rotate(trk,180).get_height()-4))
    body.blit(pygame.transform.rotate(tsu,180),
              (w-pygame.transform.rotate(tsu,180).get_width()-6,
               h-pygame.transform.rotate(trk,180).get_height()-pygame.transform.rotate(tsu,180).get_height()-4))
    fs2 = max(28, int(54*scale))
    fc  = pygame.font.SysFont("segoeuisymbol", fs2)
    big = fc.render(suit, True, col)
    body.blit(big, (w//2-big.get_width()//2, h//2-big.get_height()//2))
    fs3 = max(18, int(28*scale))
    fc2 = pygame.font.SysFont("segoeui", fs3, bold=True)
    br  = fc2.render(rank, True, col)
    body.blit(br, (w//2-br.get_width()//2, h//2+big.get_height()//2-8))
    surf.blit(body, (x,y))

def draw_card_back(surf, cx, cy, scale=1.0):
    w = int(CW*scale); h = int(CH*scale)
    x = cx-w//2;       y = cy-h//2
    r = int(12*scale)
    sh = pygame.Surface((w+6,h+6), pygame.SRCALPHA)
    pygame.draw.rect(sh, (*CARD_SHADOW,120), (3,3,w,h), border_radius=r)
    surf.blit(sh,(x-1,y+2))
    pygame.draw.rect(surf,(30,60,120),(x,y,w,h),border_radius=r)
    for i in range(0,w,12):
        pygame.draw.line(surf,(40,75,140),(x+i,y),(x+i,y+h))
    for j in range(0,h,12):
        pygame.draw.line(surf,(40,75,140),(x,y+j),(x+w,y+j))
    pygame.draw.rect(surf,(30,60,120),(x,y,w,h),border_radius=r)
    pygame.draw.rect(surf,(50,90,160),(x,y,w,h),width=2,border_radius=r)

# ── Button ────────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, cx, cy, w, h, label, col, hov, key=None, disabled=False):
        self.rect = pygame.Rect(cx-w//2, cy-h//2, w, h)
        self.label=label; self.col=col; self.hov=hov
        self.key=key; self.disabled=disabled

    def draw(self, surf):
        if self.disabled:
            rrect(surf, BTN_GREY, self.rect, r=12, bw=2, bc=(100,100,100))
            tc(surf, self.label, F_MED, GREY_DIM, self.rect.centerx, self.rect.centery)
            return
        hot = self.rect.collidepoint(pygame.mouse.get_pos())
        rrect(surf, self.hov if hot else self.col, self.rect, r=12, bw=2, bc=(255,255,255,80))
        tc(surf, self.label, F_MED, WHITE, self.rect.centerx, self.rect.centery)

    def clicked(self, event):
        if self.disabled: return False
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            if self.rect.collidepoint(event.pos): return True
        if event.type==pygame.KEYDOWN and self.key and event.key==self.key: return True
        return False

# ── Flash ─────────────────────────────────────────────────────────────────────
class Flash:
    def __init__(self): self.msg=""; self.color=WHITE; self.timer=0

    def show(self, msg, color, duration=90):
        self.msg=msg; self.color=color; self.timer=duration

    def update_draw(self, surf, cx=W//2, cy=H//2-175):
        if self.timer<=0: return
        s = F_BIG.render(self.msg, True, self.color)
        s.set_alpha(min(255, self.timer*4))
        surf.blit(s,(cx-s.get_width()//2, cy))
        self.timer-=1

# ── Card animation ────────────────────────────────────────────────────────────
class CardAnim:
    def __init__(self):
        self.active=False; self.card=None
        self.sx=self.tx=self.cx=0.0; self.cy=0; self.prog=0; self.dur=18

    def start(self, card, fx, tx, cy):
        self.active=True; self.card=card
        self.sx=fx; self.tx=tx; self.cx=float(fx); self.cy=cy; self.prog=0

    def update(self):
        if not self.active: return
        self.prog+=1
        t=self.prog/self.dur; t=t*t*(3-2*t)
        self.cx=self.sx+(self.tx-self.sx)*t
        if self.prog>=self.dur: self.active=False

    def draw(self, surf):
        if self.active and self.card:
            draw_card(surf, self.card, int(self.cx), self.cy)

# ══════════════════════════════════════════════════════════════════════════════
#  BETTING SCREEN
# ══════════════════════════════════════════════════════════════════════════════
CHIP_AMOUNTS = [10, 25, 50, 100, 250, 500]

class BettingScreen:
    def __init__(self, balance: int):
        self.balance = balance
        self.bet     = 0
        self._build()

    def _build(self):
        positions = [
            (195,375),(390,375),(585,375),
            (195,435),(390,435),(585,435),
        ]
        self.chip_btns = [
            (amt, Button(cx, cy, 155, 48, f"+${amt}", BTN_GOLD, HOV_GOLD))
            for (cx,cy), amt in zip(positions, CHIP_AMOUNTS)
        ]
        self.btn_clear = Button(770, 405, 130, 44, "CLEAR",  BTN_RED,   HOV_RED,   pygame.K_c)
        self.btn_allin = Button(770, 455, 130, 44, "ALL IN", BTN_GOLD,  HOV_GOLD,  pygame.K_a)
        self.btn_deal  = Button(W//2, 535, 230, 58, "DEAL  \u25b6", BTN_GREEN, HOV_GREEN, pygame.K_RETURN)

    @property
    def can_deal(self):
        return 1 <= self.bet <= self.balance

    def handle(self, event):
        for amt, btn in self.chip_btns:
            if btn.clicked(event) and self.bet+amt <= self.balance:
                self.bet += amt
        if self.btn_clear.clicked(event):
            self.bet = 0
        if self.btn_allin.clicked(event):
            self.bet = self.balance
        if self.can_deal and self.btn_deal.clicked(event):
            return self.bet
        return None

    def draw(self, surf):
        draw_bg(surf)

        # Title bar
        rrect(surf, UI_PANEL, pygame.Rect(0,0,W,70), r=0)
        pygame.draw.line(surf, GOLD_DIM, (0,70),(W,70),1)
        tc(surf, "HI-LO  CARD  GAME", F_MED, GOLD, W//2, 35)

        # Balance
        bp = pygame.Rect(W//2-185, 88, 370, 82)
        rrect(surf, UI_PANEL, bp, r=14, bw=2, bc=GOLD_DIM)
        tc(surf, "YOUR BALANCE", F_TINY, GOLD_DIM, W//2, 106)
        tc(surf, f"${self.balance:,}", F_BIG, GOLD, W//2, 146)

        # Bet tray
        tc(surf, "PLACE YOUR BET", F_MED, WHITE, W//2, 220)
        tray = pygame.Rect(W//2-320, 242, 640, 88)
        rrect(surf, UI_PANEL, tray, r=12, bw=1, bc=GOLD_DIM)

        if self.bet == 0:
            tc(surf, "\u2014  no bet placed  \u2014", F_SMALL, GREY_DIM, W//2, 286)
        else:
            tc(surf, f"${self.bet:,}", F_HUGE, GOLD, W//2, 286)

        if self.bet > 0:
            tc(surf, f"WIN  \u2192  ${self.bet*2:,}     |     LOSE  \u2192  ${self.balance-self.bet:,}",
               F_TINY, GREY_LIGHT, W//2, 325)

        # Chips
        tl(surf, "ADD CHIPS:", F_TINY, GREY_LIGHT, 30, 362)
        for amt, btn in self.chip_btns:
            btn.disabled = (self.bet+amt > self.balance)
            btn.draw(surf)

        self.btn_clear.draw(surf)
        self.btn_allin.draw(surf)

        self.btn_deal.disabled = not self.can_deal
        self.btn_deal.draw(surf)

        if self.balance <= 0:
            tc(surf, "You're broke! A fresh $1,000 has been added to your account.",
               F_SMALL, LOSS_RED, W//2, 600)
        else:
            tc(surf, "[ ENTER ] deal  \u00b7  [ C ] clear  \u00b7  [ A ] all-in  \u00b7  [ ESC ] quit",
               F_TINY, GREY_DIM, W//2, 600)

# ══════════════════════════════════════════════════════════════════════════════
#  GAME SCREEN
# ══════════════════════════════════════════════════════════════════════════════
class Game:
    CARD_Y = 310
    PREV_X = 280
    CURR_X = 620

    def __init__(self, balance: int, bet: int):
        self.balance      = balance   # live balance, updated each guess
        self.start_balance= balance   # snapshot for net-change display
        self.bet          = bet
        self.deck         = make_deck()
        random.shuffle(self.deck)
        self.current      = self.deck.pop()
        self.prev         = None
        self.streak       = 0
        self.correct      = 0         # guesses won this round
        self.wrong        = 0         # guesses lost this round
        self.state        = "playing"
        self.flash        = Flash()
        self.anim         = CardAnim()
        self._build_buttons()

    def _build_buttons(self):
        self.btn_hi   = Button(295, 525, 188, 55, "HIGHER  \u25b2", BTN_GREEN, HOV_GREEN, pygame.K_h)
        self.btn_lo   = Button(605, 525, 188, 55, "LOWER   \u25bc", BTN_RED,   HOV_RED,   pygame.K_l)
        self.btn_next = Button(W//2, 450, 240, 55, "NEXT ROUND  \u25b6", BTN_GREEN, HOV_GREEN, pygame.K_r)
        self.btn_quit = Button(W//2, 515, 240, 46, "QUIT", BTN_GREY, HOV_GREY, pygame.K_q)

    def guess(self, higher: bool):
        if self.state != "playing" or self.anim.active: return
        if not self.deck:
            self.state = "over"
            return
        nxt = self.deck.pop()
        cv  = RANK_VAL[self.current[0]]
        nv  = RANK_VAL[nxt[0]]
        ok  = (higher and nv > cv) or (not higher and nv < cv)
        self.prev    = self.current
        self.current = nxt
        self.anim.start(nxt, W+80, self.CURR_X, self.CARD_Y)

        if ok:
            self.balance += self.bet
            self.streak  += 1
            self.correct += 1
            msg = f"+${self.bet:,}  \U0001f525\xd7{self.streak}" if self.streak > 1 else f"+${self.bet:,}"
            self.flash.show(msg, WIN_GREEN)
        else:
            self.balance -= self.bet
            self.streak   = 0
            self.wrong   += 1
            self.flash.show(f"-${self.bet:,}", LOSS_RED)
            if self.balance <= 0:
                self.balance = 0
                self.state   = "over"

    def cash_out(self):
        if self.state == "playing" and not self.anim.active:
            self.state = "over"

    def handle(self, event):
        if self.state == "playing":
            if self.btn_hi.clicked(event): self.guess(True)
            elif self.btn_lo.clicked(event): self.guess(False)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:     self.guess(True)
                if event.key == pygame.K_DOWN:   self.guess(False)
                if event.key in (pygame.K_c, pygame.K_ESCAPE): self.cash_out()
        elif self.state == "over":
            if self.btn_next.clicked(event): return "next"
            if self.btn_quit.clicked(event): return "quit"
        return None

    def update(self):
        self.anim.update()

    def draw(self):
        draw_bg(screen)

        # ── Top bar ──
        rrect(screen, UI_PANEL, pygame.Rect(0,0,W,70), r=0)
        pygame.draw.line(screen, GOLD_DIM, (0,70),(W,70),1)

        # Live balance (updates every guess)
        tl(screen, "BALANCE", F_TINY, GOLD_DIM, 18, 18)
        tl(screen, f"${self.balance:,}", F_BIG, GOLD, 18, 47)

        # Bet per guess
        tc(screen, "BET / GUESS", F_TINY, GOLD_DIM, W//2, 18)
        tc(screen, f"${self.bet:,}", F_MED, AMBER, W//2, 47)

        # Round tally (right side)
        tr(screen, f"\u2713 {self.correct}   \u2717 {self.wrong}", F_SMALL, GREY_LIGHT, W-10, 28)
        tr(screen, f"DECK  {len(self.deck)}", F_TINY, GREY_LIGHT, W-10, 57)

        if self.streak > 1:
            tc(screen, f"\U0001f525 streak \xd7{self.streak}", F_TINY, GOLD, W//2, 57)

        if self.state == "playing":
            tc(screen, "PREVIOUS", F_TINY, (140,200,140), self.PREV_X, 162)
            tc(screen, "CURRENT",  F_TINY, (140,200,140), self.CURR_X, 162)

            mid = (self.PREV_X + self.CURR_X)//2
            pygame.draw.polygon(screen, GOLD_DIM, [
                (mid-18,self.CARD_Y),(mid+18,self.CARD_Y),(mid,self.CARD_Y-28)])
            pygame.draw.polygon(screen, GOLD_DIM, [
                (mid-18,self.CARD_Y),(mid+18,self.CARD_Y),(mid,self.CARD_Y+28)])
            tc(screen, "OR", F_TINY, GOLD_DIM, mid, self.CARD_Y)

            if self.prev:
                draw_card(screen, self.prev, self.PREV_X, self.CARD_Y, scale=0.95, alpha=155)
            else:
                draw_card_back(screen, self.PREV_X, self.CARD_Y, scale=0.95)

            if self.anim.active: self.anim.draw(screen)
            else: draw_card(screen, self.current, self.CURR_X, self.CARD_Y)

            self.btn_hi.draw(screen)
            self.btn_lo.draw(screen)

            tc(screen, "[ H ] or \u2191", F_TINY, GREY_LIGHT, self.btn_hi.rect.centerx, 577)
            tc(screen, "[ L ] or \u2193", F_TINY, GREY_LIGHT, self.btn_lo.rect.centerx, 577)
            tc(screen, "[ C ] or ESC = cash out", F_TINY, GREY_DIM, W//2, 610)

            self.flash.update_draw(screen, W//2, H//2-180)

        elif self.state == "over":
            self._draw_game_over()

    def _draw_game_over(self):
        ov = pygame.Surface((W,H), pygame.SRCALPHA)
        ov.fill((0,0,0,170)); screen.blit(ov,(0,0))

        net  = self.balance - self.start_balance
        won  = net >= 0
        bcol = WIN_GREEN if won else LOSS_RED

        panel = pygame.Rect(W//2-255, H//2-210, 510, 430)
        rrect(screen, UI_PANEL, panel, r=20, bw=2, bc=bcol)

        # Title
        if self.balance <= 0:
            title = "BROKE!"
        elif won:
            title = "CASHED OUT!" if self.state == "over" else "ROUND OVER"
        else:
            title = "ROUND OVER"
        tc(screen, title, F_BIG, bcol, W//2, H//2-168)

        # Per-guess summary
        tc(screen, f"\u2713 {self.correct} correct   \u2717 {self.wrong} wrong   bet ${self.bet:,}/guess",
           F_SMALL, GREY_LIGHT, W//2, H//2-115)

        # Net change
        sign = "+" if net >= 0 else ""
        tc(screen, f"Round P&L:  {sign}${net:,}", F_MED, bcol, W//2, H//2-72)

        # New balance
        bal_col = GOLD if self.balance > 0 else LOSS_RED
        tc(screen, f"Balance:  ${self.balance:,}", F_MED, bal_col, W//2, H//2-32)

        draw_card(screen, self.current, W//2, H//2+65, scale=0.65)

        if self.balance > 0:
            self.btn_next.draw(screen)
        self.btn_quit.draw(screen)

        if self.balance <= 0:
            tc(screen, "You're broke! A fresh $1,000 awaits on next launch.",
               F_SMALL, LOSS_RED, W//2, H//2+192)
        else:
            tc(screen, "[ R ] next round   [ Q ] quit", F_TINY, GREY_LIGHT, W//2, H//2+188)

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    balance = load_balance()

    while True:
        # Broke? give a fresh start
        if balance <= 0:
            balance = STARTING_BALANCE
            save_balance(balance)

        # ── Betting screen loop ──
        betting = BettingScreen(balance)
        confirmed_bet = None
        while confirmed_bet is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_balance(balance); pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    save_balance(balance); pygame.quit(); sys.exit()
                confirmed_bet = betting.handle(event)
            betting.draw(screen)
            pygame.display.flip()
            clock.tick(60)

        # ── Game loop ──
        game   = Game(balance, confirmed_bet)
        action = None
        while action is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_balance(game.balance); pygame.quit(); sys.exit()
                action = game.handle(event)
            game.update()
            game.draw()
            pygame.display.flip()
            clock.tick(60)

        # ── Settle ──
        balance = game.balance
        save_balance(balance)

        if action == "quit":
            pygame.quit(); sys.exit()
        # "next" → loop to betting screen

if __name__ == "__main__":
    main()