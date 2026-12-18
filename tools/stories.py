"""Text and illustrations of the built-in books (text lines are separated by |, None = no picture)."""
from art import *

BEN = dict(hair="#5a3a22", shirt="#f4b740", pants="#39507a")
GIRL = dict(hair="#2f2a35", shirt="#f2849e", pants="#7a5a9a", style="girl")
MIA = dict(hair="#a2522b", shirt="#6cbf84", pants="#4a6a8a", style="girl")
TOM = dict(hair="#2f2a35", shirt="#5fae8b", pants="#39507a")
COAT = dict(hair="#2f2a35", shirt="#ffcb3d", pants="#39507a", coat=True, boots="#e8483f")
PUP = dict(c="#e6dccb", d="#b5a58c")
PJ = "#86a9e0"
BLUE = "#a8dcf0"
NIGHT_WIN = moon(640, 120, 28) + star(530, 110, 9) + star(560, 190, 7)


def park(*p):
    return svg(sky(), sun(), cloud(170, 95), cloud(470, 70, .7), ground(), *p)


def grey(*p):
    return svg(sky("#8fa9bb", "#cfdde4"), cloud(160, 70, 1.3, "#b4c4ce"), cloud(430, 50, 1.2, "#a6b8c4"), cloud(680, 80, 1.2, "#b4c4ce"),
               ground(430, "#7db766", "#9cc988"), rain(), *p)


def night(*p, m=None):
    return svg(sky("#1c2450", "#4a5a9a"), stars(), moon(*m) if m else "", ground(440, "#34598a", "#2c4a78"), *p)


def mound(x, y, w=80):
    return pa(f"M{x-w} {y+6}Q{x} {y-46} {x+w} {y+6}Z", "#9a6a43")


def can(x, y, s=1):
    return g(x, y, s, pa("M-34 -50L-82 -84", "none", "#5b9bd0", 13), el(-85, -88, 16, 9, "#5b9bd0"), pa("M30 -46Q74 -44 34 -10", "none", "#5b9bd0", 9),
             rc(-36, -62, 72, 62, "#6fb1e0", 10), *[ln(-92 - i * 8, -78 + i * 4, -104 - i * 10, -44 + i * 8, "#7fc1de", 4) for i in range(3)])


def bedroom(*p, dark=True):
    if not dark:
        return svg(room("#dcecf7", dots="#c9e0f0"), *p)
    return svg(room("#4b5a94", "#6a5580", dots="#5868a6"), *p)


def bear_in_bed(eye):
    return [window(480, 60, 220, 190, "#1c2450", NIGHT_WIN), bed(420, 540, 1.4, over=False),
            bear(236, 560, 1.15, head_only=True, eye=eye), g(420, 540, 1.4, bed_cover("#e58a9b"))]


def drops(*pts):
    return "".join(pa(f"M{x} {y}q-12 22 0 26q12 -4 0 -26Z", "#7fc1de") for x, y in pts)


def window_rain():
    return "".join(ln(345 + (i * 67) % 330, 90 + (i * 53) % 230, 338 + (i * 67) % 330, 116 + (i * 53) % 230, "#cfe6f2", 4) for i in range(26))


def tall_plant(x, y):
    leaf = [g(x + 2, y - 55 - i * 62, 1, pa("M0 0Q%d -52 %d -16Q%d 16 0 0Z" % ((56, 86, 50) if i % 2 else (-56, -86, -50)), "#6cc05c")) for i in range(4)]
    return pa(f"M{x} {y}Q{x+14} {y-145} {x} {y-290}", "none", "#4f9a45", 15) + "".join(leaf) + el(x, y - 299, 24, 30, "#86d272")


GREEN = "#cfeae4"
GDOT = "#bfe0d8"

BOOKS = [
    dict(slug="01-the-red-ball", title="The Red Ball", accent="#d9604a",
         desc="Ben and his dog Max play with a red ball. But where does the ball go?",
         cover=lambda: park(tree(150, 450, 1.0), bush(650, 450), kid(310, 545, 1.45, **BEN, arms=("down", "up"), mth="open"), dog(520, 545, 1.35, mth="open"), ball(450, 235, 46)),
         pages=[
             ("Ben Has a Ball", "Ben has a ball.|The ball is red.|Ben likes his red ball.",
              lambda: svg(room(), window(90, 90, 210, 190, BLUE), rug(440, 525), kid(440, 530, 1.6, **BEN, arms=("down", "out")), ball(592, 372, 42))),
             ("Max the Dog", "Ben has a dog, too.|The dog is Max.|Max likes the red ball.",
              lambda: svg(room("#e3f1dc", dots="#d2e6c8"), window(500, 90, 210, 190, BLUE), rug(400, 525, 280), kid(230, 530, 1.5, **BEN, arms=("down", "out")), dog(470, 530, 1.6, mth="open"), ball(680, 498, 36))),
             ("At the Park", "Ben and Max go to the park.|It is a sunny day.|The sky is blue.",
              lambda: park(tree(120, 440), tree(700, 440, .8), daisy(150, 560), daisy(640, 570), dog(530, 530, 1.2, mth="open"), kid(330, 530, 1.2, **BEN, arms=("out", "up")), ball(215, 410, 30))),
             ("Up, Up, Up!", "Ben kicks the ball.|It is a big kick!|The ball goes up, up, up!",
              lambda: park(tree(110, 440, .8), kid(260, 540, 1.3, **BEN, arms=("out", "up"), mth="open"), dog(440, 540, 1.1, mth="open"),
                           *[el(400 + i * 34, 330 - i * 42, 6, 6, "#ffffff") for i in range(5)], ball(590, 92, 34))),
             ("Oh No!", "Oh no! Where is the ball?|Ben looks and looks.|Max looks and looks.",
              lambda: park(bush(110, 450), bush(700, 455, 1.2), kid(300, 545, 1.4, **BEN, arms=("up", "up"), mth="o", eye="wide"), dog(500, 545, 1.35, mth="sad", eye="wide"))),
             ("Under the Tree", "Is it under the tree?|Ben sees something red.|No! It is an apple.",
              lambda: park(tree(590, 520, 1.6, apples=True), kid(230, 545, 1.35, **BEN, arms=("down", "out"), mth="o"), el(440, 530, 20, 19, "#e8483f"), ln(440, 513, 445, 500, "#6b4a2c", 5), pa("M446 504q16 -12 22 2q-12 10 -22 -2Z", "#62b554"))),
             ("In the Box", "Is it in the box?|Ben opens the box.|No! It is a cat.",
              lambda: park(tree(90, 430, .8), box(540, 545, 1.35, False), cat(540, 552, 1.2, "#9a9aa8", "#777786", pose="head", eye="wide"), box(540, 545, 1.35), kid(260, 545, 1.35, **BEN, arms=("down", "out"), mth="open", eye="wide"))),
             ("Max Runs", "Max runs and runs.|He runs to the water.|He sees something red!",
              lambda: park(tree(110, 430, .8), el(600, 510, 250, 60, "#6db9dc"), el(560, 494, 120, 12, "#a5daec"), ball(670, 490, 24), dog(260, 520, 1.5, mth="open", eye="wide"), *[ln(40, 440 + i * 26, 95, 440 + i * 26, "#ffffff", 6) for i in range(3)])),
             ("The Red Ball", "“Woof! Woof!”|It is the red ball!|A duck has the ball.",
              lambda: park(el(440, 510, 400, 80, "#6db9dc"), el(330, 480, 140, 12, "#a5daec"), el(580, 550, 130, 11, "#a5daec"), duck(400, 500, 1.7), ball(590, 480, 40), dog(120, 440, 1, mth="open"))),
             ("Good Dog!", "“Good dog, Max!” says Ben.|Ben is happy.|Max is happy, too.",
              lambda: park(tree(690, 440), daisy(90, 560), daisy(150, 575, .9, "#ffd0dc"), kid(310, 545, 1.45, **BEN, arms=("up", "out"), mth="open"), dog(500, 545, 1.45, mth="open"), ball(690, 510, 36))),
         ]),
    dict(slug="02-where-is-momo", title="Where Is Momo?", accent="#e08a2c",
         desc="Momo the cat is playing a game. Can you find her?",
         cover=lambda: svg(room(GREEN, dots=GDOT), rug(400, 540, 300, "#f2849e"), box(400, 545, 2.0, False), cat(400, 560, 1.9, pose="head", eye="wide"), box(400, 545, 2.0)),
         pages=[
             ("This Is Momo", "This is Momo.|Momo is my cat.|She is small and orange.",
              lambda: svg(room(GREEN, dots=GDOT), window(80, 80, 200, 190, BLUE), rug(430, 530, 250), cat(430, 530, 2.1))),
             ("Let’s Play", "Today we play a game.|I close my eyes.|One, two, three!",
              lambda: svg(room(GREEN, dots=GDOT), window(520, 80, 200, 190, BLUE), rug(360, 530), kid(360, 535, 1.75, **GIRL, arms=("eyes", "eyes"), eye="none"), cat(660, 540, .95, flip=True))),
             ("On the Bed", "Where is Momo?|Is she on the bed?|No. I see a hat.",
              lambda: bedroom(window(500, 60, 200, 170, BLUE), bed(490, 520, 1.25), pa("M450 355Q452 300 500 300Q548 300 550 355Z", "#e8483f"), rc(424, 350, 152, 16, "#b8342c", 8), kid(120, 555, 1.3, **GIRL, arms=("down", "up"), mth="o"), dark=False)),
             ("Under the Table", "Is she under the table?|I look down.|No. I see my shoes.",
              lambda: svg(room("#fdeed0"), table(500, 530, 1.5), el(500, 298, 46, 12, "#ffffff"), el(486, 284, 18, 17, "#e8483f"), el(514, 284, 18, 17, "#8ccf5f"), shoe(440, 522, 1.1), shoe(560, 522, 1.1), kid(150, 550, 1.4, **GIRL, arms=("down", "out"), mth="o"))),
             ("In the Box", "Is she in the box?|I open the box.|No. I see my teddy bear.",
              lambda: svg(room("#e6e0f5", dots="#d8cfee"), rug(510, 545, 230, "#a9c9ee"), box(510, 545, 1.5, False), bear(510, 600, 1.25, c="#c99a6b", l="#f1d9b8", head_only=True), box(510, 545, 1.5), kid(190, 550, 1.45, **GIRL, arms=("down", "out"), mth="open"))),
             ("Behind the Tree", "I go out.|Is she behind the tree?|No. I see a blue bird.",
              lambda: park(tree(540, 530, 1.7), bird(670, 545, 1.2), kid(220, 550, 1.4, **GIRL, arms=("out", "out"), mth="o"))),
             ("I Am Tired", "I look and look.|Now I am tired.|I sit on the sofa.",
              lambda: svg(room(), window(60, 60, 180, 150, BLUE), sofa(430, 530, 1.5), kid(430, 470, 1.35, **GIRL, sit=True, mth="sad", eye="shut"))),
             ("A Long Tail", "What is this?|I see a tail!|It is long and orange.",
              lambda: svg(room(), pa("M620 420Q700 340 650 250Q622 196 676 160", "none", "#f39a3d", 28), pa("M654 190Q656 172 676 160", "none", "#d97a1e", 28), sofa(430, 530, 1.5), kid(390, 470, 1.35, **GIRL, sit=True, arms=("down", "up"), mth="open", eye="wide"))),
             ("Meow!", "“Meow!” says Momo.|She is behind the sofa!|“I see you, Momo!”",
              lambda: svg(room(), cat(540, 400, 1.25, pose="head", mth="open"), sofa(430, 530, 1.5), kid(160, 560, 1.45, **GIRL, arms=("up", "up"), mth="open"))),
             ("Good Cat", "I hug Momo.|She is soft and warm.|“Let’s play again!”",
              lambda: svg(room(GREEN, dots=GDOT), rug(400, 540, 270), star(140, 150, 26, "#ffd98a"), star(660, 190, 30, "#ffd98a"), kid(400, 545, 2.0, **GIRL, eye="shut"), cat(400, 548, 1.1, eye="shut"), el(350, 462, 21, 18, "#ffd9b8"), el(450, 462, 21, 18, "#ffd9b8"))),
         ]),
    dict(slug="03-the-little-seed", title="The Little Seed", accent="#4fa36a",
         desc="Mia has a very small seed. What will it be?",
         cover=lambda: park(sunflower(530, 560, 290, 1.2), kid(270, 555, 1.6, **MIA, arms=("up", "out"), mth="open"), bee(390, 150, 1.2)),
         pages=[
             ("A Small Seed", "Mia has a seed.|It is brown.|It is very, very small.",
              lambda: park(kid(310, 550, 1.7, **MIA, arms=("down", "out")), el(510, 372, 64, 64, "#ffffff", 'opacity="0.75"'), seed(510, 372, 1.9))),
             ("In the Ground", "Mia makes a hole.|She puts the seed in the hole.|“Good night, little seed.”",
              lambda: park(tree(110, 430, .8), el(530, 530, 100, 22, "#7a5233"), el(530, 533, 70, 13, "#54351f"), seed(530, 500, 1.2), kid(290, 550, 1.5, **MIA, arms=("down", "out")))),
             ("Water", "Mia gives the seed water.|“Drink, little seed!|Grow big and tall!”",
              lambda: park(bush(90, 440), mound(410, 540, 80), kid(640, 550, 1.4, **MIA, arms=("out", "down"), mth="open"), can(525, 440, 1.1))),
             ("Mia Waits", "The sun is warm.|Mia sits and waits.|One day, two days, three days.",
              lambda: svg(sky("#ffd9a0", "#fff3d8"), sun(400, 150, 80), ground(), mound(540, 535, 80), kid(290, 540, 1.5, **MIA, sit=True))),
             ("Rain", "Now the rain comes.|Drip, drop! Drip, drop!|The rain is good for the seed.",
              lambda: grey(mound(590, 545, 90), kid(270, 550, 1.4, **MIA, arms=("down", "up"), mth="open"), umbrella(358, 200, 1.1, "#ef7f9a", "#f7a9bc"))),
             ("A Green Leaf", "Look! Look!|Mia sees a green leaf.|“Hello, little plant!”",
              lambda: park(mound(530, 545, 95), sprout(530, 522, 1.5), kid(270, 550, 1.5, **MIA, arms=("up", "up"), mth="open", eye="wide"))),
             ("Up It Goes", "The plant grows and grows.|Now it is as tall as Mia.|Mia gives it water every day.",
              lambda: park(tree(90, 420, .7), mound(530, 545, 80), tall_plant(530, 525), kid(290, 550, 1.45, **MIA, arms=("down", "up")))),
             ("A Big Flower", "One morning, Mia sees a flower.|It is big and yellow.|It is a sunflower!",
              lambda: park(sunflower(530, 555, 310, 1.15), kid(260, 550, 1.45, **MIA, arms=("up", "up"), mth="open", eye="wide"))),
             ("New Friends", "A bee comes.|A bird comes, too.|They like the yellow flower.",
              lambda: park(sunflower(400, 565, 290, 1.25), bee(225, 190, 1.7), bee(610, 330, 1.3, flip=True), bird(620, 540, 1.5, flip=True), daisy(160, 560, 1.2), daisy(230, 578))),
             ("Many Seeds", "The flower gives Mia new seeds.|Now she has many seeds.|“Thank you, flower!”",
              lambda: park(sunflower(130, 555, 280), sunflower(690, 555, 250), kid(400, 550, 1.6, **MIA, arms=("out", "out"), mth="open"),
                           *[seed(x, y, .9, r) for x, y, r in ((272, 360, 10), (250, 335, 50), (292, 336, -20), (528, 360, 15), (550, 334, -40), (510, 334, 30), (400, 150, 0), (350, 170, 40), (452, 168, -35))])),
         ]),
    dict(slug="04-a-rainy-day", title="A Rainy Day", accent="#3a7fbd",
         desc="It is raining. Tom goes out and meets some new friends.",
         cover=lambda: grey(puddle(400, 555, 280), kid(370, 548, 1.5, **COAT, arms=("down", "up"), mth="open"), umbrella(464, 190, 1.2), frog(590, 552, 1.2), snail(180, 560, .9)),
         pages=[
             ("Tom Looks Out", "Tom looks out the window.|It is raining.|“Oh no!” says Tom.",
              lambda: svg(room("#dfe7ef", dots="#d0dbe6"), window(330, 80, 360, 260, "#93aebf", window_rain()), kid(190, 550, 1.6, **TOM, arms=("down", "up"), mth="sad"))),
             ("A Yellow Coat", "Tom has a yellow coat.|He has red boots.|He has a blue umbrella, too.",
              lambda: svg(room("#f6e3ea", dots="#efd3de"), rug(400, 540, 240, "#a9c9ee"), kid(340, 545, 1.6, **COAT, arms=("down", "up"), mth="open"), umbrella(441, 175, 1.2))),
             ("Splash!", "Tom goes out.|He jumps in the water.|Splash! Splash!",
              lambda: grey(puddle(400, 540, 250), kid(400, 500, 1.5, **COAT, arms=("up", "up"), mth="open"), drops((250, 430), (210, 470), (290, 400), (520, 400), (560, 440), (600, 474)))),
             ("Hello, Frog!", "Tom sees a frog.|The frog is green.|“Hello, Frog!” says Tom.",
              lambda: grey(puddle(590, 550, 170), frog(600, 548, 1.8), kid(230, 550, 1.4, **COAT, arms=("down", "up"), mth="open"), umbrella(318, 200, 1.1))),
             ("Jump! Jump!", "The frog jumps.|Tom jumps, too.|Jump! Jump! Jump!",
              lambda: grey(puddle(270, 560, 120), puddle(570, 560, 120), kid(270, 490, 1.45, **COAT, arms=("up", "up"), mth="open"), frog(570, 440, 1.8, jump=True))),
             ("A Slow Snail", "Tom sees a snail.|The snail is very slow.|Tom walks slowly, too.",
              lambda: grey(snail(570, 555, 1.8), daisy(740, 555), kid(240, 550, 1.4, **COAT, arms=("down", "up")), umbrella(328, 200, 1.1))),
             ("A Small Dog", "Tom sees a small dog.|The dog is wet.|It is cold and sad.",
              lambda: grey(puddle(590, 550, 170), dog(590, 545, 1.35, **PUP, mth="sad", wet=True, flip=True), kid(210, 550, 1.4, **COAT, arms=("down", "up"), mth="o"), umbrella(298, 200, 1.1))),
             ("Come Here", "“Come here, little dog!”|Now the dog is under the umbrella.|The dog is happy.",
              lambda: grey(dog(520, 545, 1.15, **PUP, mth="open", flip=True), kid(310, 550, 1.4, **COAT, arms=("down", "up"), mth="open"), umbrella(400, 235, 1.65))),
             ("A Rainbow", "The rain stops.|Look up at the sky!|It is a big rainbow!",
              lambda: svg(sky(), sun(740, 70, 34), rainbow(400, 440, 330, 24), cloud(80, 430, 1), cloud(720, 425, 1), ground(450), kid(320, 555, 1.25, **COAT, arms=("up", "up"), mth="open"), dog(490, 555, 1.1, **PUP, mth="open"))),
             ("A New Friend", "Tom goes home with the dog.|He has a new friend.|“I like rainy days!” says Tom.",
              lambda: svg(sky("#ffd3a8", "#fff0da"), ground(), house(610, 450, 1.4), tree(90, 430, .8), kid(230, 555, 1.35, **COAT, arms=("up", "down"), mth="open"), dog(400, 555, 1.1, **PUP, mth="open"))),
         ]),
    dict(slug="05-good-night-little-bear", title="Good Night, Little Bear", accent="#4b5a94",
         desc="Little Bear cannot sleep. He says good night to all his friends.",
         cover=lambda: night(tree(150, 480, 1.0, "#2f6a5c", "#3b7d6b"), bear(400, 552, 1.75, pj=PJ, arms=("down", "up")), star(560, 180, 34, face=True), star(250, 110, 22), m=(640, 90, 45)),
         pages=[
             ("It Is Night", "It is night.|The sky is dark.|Little Bear is in bed.", lambda: bedroom(*bear_in_bed("open"))),
             ("No Sleep", "But he cannot sleep.|His eyes are open.|He gets up.",
              lambda: bedroom(window(480, 60, 220, 190, "#1c2450", NIGHT_WIN), bed(560, 520, 1.05, "#e58a9b"), bear(210, 560, 1.6, pj=PJ, eye="wide", mth="o"))),
             ("The Moon", "Little Bear looks at the moon.|It is big and round.|“Good night, Moon.”",
              lambda: night(house(90, 450, .7, lit=True), bear(270, 555, 1.5, pj=PJ, arms=("down", "up")), m=(560, 190, 110))),
             ("The Stars", "He looks at the stars.|One, two, three, four, five!|“Good night, Stars.”",
              lambda: night(*[star(x, y, r, face=True) for x, y, r in ((130, 160, 44), (270, 80, 40), (420, 150, 48), (570, 80, 42), (700, 170, 44))], bear(400, 570, 1.45, pj=PJ, arms=("up", "up"), mth="open"))),
             ("The Owl", "An owl is in the tree.|“Hoo, hoo!” says the owl.|“Good night, Owl.”",
              lambda: night(tree(610, 540, 1.7, "#2f6a5c", "#3b7d6b"), pa("M600 340Q500 332 420 340", "none", "#7a5233", 20), owl(470, 332, 1.2), bear(200, 560, 1.45, pj=PJ, arms=("down", "up")), m=(90, 100, 40))),
             ("The Rabbit", "A white rabbit is sleeping.|Shh! Be quiet.|“Good night, Rabbit.”",
              lambda: night(bush(690, 470, 1.3, "#2f6a5c"), rabbit(520, 555, 1.6), zzz(560, 400), bear(190, 560, 1.45, pj=PJ, arms=("down", "front")), m=(660, 100, 44))),
             ("The Fish", "The fish are sleeping, too.|They sleep in the water.|“Good night, Fish.”",
              lambda: night(el(520, 515, 320, 80, "#3f7fb0"), el(450, 455, 130, 8, "#78aed2"), fish(400, 505, 1.2), fish(560, 550, 1, "#ffd166"), fish(660, 495, 1, "#e58a9b", flip=True), bear(130, 530, 1.35, pj=PJ, arms=("down", "out")), m=(600, 110, 50))),
             ("Go Home", "Now Little Bear is cold.|He wants his mom.|He runs home.",
              lambda: night(house(600, 480, 1.5, lit=True), tree(390, 450, .7, "#2f6a5c", "#3b7d6b"), bear(220, 560, 1.4, pj=PJ, arms=("out", "out"), mth="o"), m=(110, 100, 42))),
             ("Mom", "Mom gives him warm milk.|She gives him a big hug.|“I love you, Little Bear.”",
              lambda: svg(room("#f7dcb5", "#b98560", dots="#f0cd9c"), rug(400, 545, 300), bear(320, 555, 2.1, c="#8f5f3a", apron=True, eye="shut", arms=("down", "out")), bear(520, 555, 1.35, pj=PJ, arms=("front", "front"), eye="shut"), rc(499, 448, 42, 42, "#ffffff", 6), pa("M512 438q-8 -12 0 -22M528 438q-8 -12 0 -22", "none", "#ffffff", 4))),
             ("Good Night", "Little Bear is in bed again.|He closes his eyes.|Good night, Little Bear.", lambda: bedroom(*bear_in_bed("sleep"), zzz(300, 290))),
         ]),
    dict(slug="06-i-see-a-cat", title="I See a Cat", accent="#2f6f73",
         desc="A first book with very short, easy words. No pictures.",
         pages=[
             ("A Cat", "I see a cat.|It is a big cat.|Hi, cat!", None),
             ("A Dog", "I see a dog.|It is a big dog.|Hi, dog!", None),
             ("Run", "The cat can run.|The dog can run.|I can run, too!", None),
             ("Go Up", "The cat can go up.|Up, up, up!|Can the dog go up?|No!", None),
             ("Go Down", "Go down, cat!|The cat is down.|Good cat!", None),
             ("My Hat", "I see a hat.|It is a red hat.|It is my hat!", None),
             ("In My Hat", "The cat is in my hat.|No, cat, no!|It is my hat!", None),
             ("On My Bed", "The dog is on my bed.|No, dog, no!|It is my bed!", None),
             ("We Sit", "Sit, cat, sit.|Sit, dog, sit.|I sit, too.|We sit.", None),
             ("I Love You", "I see you, cat.|I see you, dog.|I love you!", None),
         ]),
]
