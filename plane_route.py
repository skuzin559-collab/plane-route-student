import math
import matplotlib.pyplot as plt

# Входные данные
# Точка A - откуда стартуем
A_x = 0.0
A_y = 0.0

# Точка B - куда нужно прилететь
B_x = 30.0
B_y = 6.0

# Куда смотрит нос самолёта в начале (в градусах)
# 0 - вправо, 90 - вверх
heading_deg = 90.0

# Минимальный радиус поворота
R = 3.0

# Переводим угол в радианы
heading = math.radians(heading_deg)

# ============================================================
# Функция для подсчёта одного варианта поворота
# turn = 1  -> поворот налево
# turn = -1 -> поворот направо
# ============================================================
def count_route(turn):
    # Центр окружности, по которой будем поворачивать
    # Он находится слева или справа от самолёта на расстоянии R
    cx = A_x + turn * R * (-math.sin(heading))
    cy = A_y + turn * R * math.cos(heading)

    # Расстояние от центра окружности до точки B
    dx = B_x - cx
    dy = B_y - cy
    d = math.sqrt(dx * dx + dy * dy)

    # Если B внутри окружности - так долететь нельзя
    if d < R:
        return None

    # Угол от центра к точке B
    alpha = math.atan2(dy, dx)

    # Угол между линией на B и касательной
    beta = math.acos(R / d)

    # Угол точки A на окружности
    phi_start = heading - turn * math.pi / 2

    # Угол точки, где сходим с окружности на прямую
    phi_leave = alpha - turn * beta

    # Сколько градусов нужно проехать по дуге
    # % (2*pi) чтобы угол был от 0 до 2*pi
    arc_angle = (turn * (phi_leave - phi_start)) % (2 * math.pi)

    # Длина дуги
    arc_len = R * arc_angle

    # Координаты точки схода с окружности
    leave_x = cx + R * math.cos(phi_leave)
    leave_y = cy + R * math.sin(phi_leave)

    # Длина прямого участка
    straight_dx = B_x - leave_x
    straight_dy = B_y - leave_y
    straight_len = math.sqrt(straight_dx * straight_dx + straight_dy * straight_dy)

    # Общая длина
    total = arc_len + straight_len

    # Возвращаем все нужные данные списком
    # [поворот, центр_x, центр_y, phi_start, arc_angle,
    #  leave_x, leave_y, arc_len, straight_len, total]
    return [turn, cx, cy, phi_start, arc_angle, leave_x, leave_y, arc_len, straight_len, total]


# ============================================================
# Основная программа
# ============================================================

# Считаем два варианта: налево и направо
route_left = count_route(1)
route_right = count_route(-1)

# Собираем список рабочих вариантов
routes = []
if route_left is not None:
    routes.append(route_left)
if route_right is not None:
    routes.append(route_right)

# Центры обеих окружностей (для рисования)
center_left_x = A_x + 1 * R * (-math.sin(heading))
center_left_y = A_y + 1 * R * math.cos(heading)

center_right_x = A_x + (-1) * R * (-math.sin(heading))
center_right_y = A_y + (-1) * R * math.cos(heading)

# Рисуем
fig, ax = plt.subplots(figsize=(9, 7))
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)

# Рисуем окружности
circle1 = plt.Circle((center_left_x, center_left_y), R, fill=False, linestyle="--", color="gray")
circle2 = plt.Circle((center_right_x, center_right_y), R, fill=False, linestyle="--", color="gray")
ax.add_patch(circle1)
ax.add_patch(circle2)
ax.plot(center_left_x, center_left_y, ".", color="gray")
ax.plot(center_right_x, center_right_y, ".", color="gray")
ax.annotate("левая окружность", (center_left_x, center_left_y),
            textcoords="offset points", xytext=(5, 5), color="gray", fontsize=8)
ax.annotate("правая окружность", (center_right_x, center_right_y),
            textcoords="offset points", xytext=(5, 5), color="gray", fontsize=8)

if len(routes) == 0:
    print("Из точки A в точку B так долететь нельзя.")
    print("Точка B лежит внутри обеих окружностей поворота.")
    print("Нужен больший разворот или меньший R.")
else:
    # Ищем самый короткий маршрут
    best = routes[0]
    for r in routes:
        if r[9] < best[9]:   # сравниваем total (9-й элемент)
            best = r

    # Рисуем все варианты
    for r in routes:
        is_best = (r is best)

        turn = r[0]
        cx = r[1]
        cy = r[2]
        phi_start = r[3]
        arc_angle = r[4]
        leave_x = r[5]
        leave_y = r[6]
        total = r[9]

        # Точки на дуге
        xs = []
        ys = []
        n = 100
        for i in range(n + 1):
            t = i / n
            phi = phi_start + turn * arc_angle * t
            x = cx + R * math.cos(phi)
            y = cy + R * math.sin(phi)
            xs.append(x)
            ys.append(y)

        # Добавляем прямую до B
        xs.append(B_x)
        ys.append(B_y)

        if is_best:
            color = "tab:red"
            width = 3
            alpha = 1.0
            label = "кратчайший: " + str(round(total, 2))
        else:
            color = "tab:blue"
            width = 1.2
            alpha = 0.6
            label = "другой вариант: " + str(round(total, 2))

        ax.plot(xs, ys, color=color, linewidth=width, alpha=alpha, label=label)
        ax.plot(leave_x, leave_y, "o", color="black", markersize=4)

    # Вывод информации
    if best[0] == 1:
        side = "налево"
    else:
        side = "направо"

    print("Кратчайший маршрут: повернуть", side + ", затем лететь прямо")
    print("  длина дуги:   ", round(best[7], 3))
    print("  длина прямой: ", round(best[8], 3))
    print("  всего:        ", round(best[9], 3))
    print("  угол поворота:", round(math.degrees(best[4]), 1), "градусов")

    ax.legend(loc="best")

# Точки A и B
ax.plot(A_x, A_y, "go", markersize=9)
ax.plot(B_x, B_y, "ms", markersize=9)
ax.annotate("A", (A_x, A_y), textcoords="offset points", xytext=(-12, -14), fontsize=12)
ax.annotate("B", (B_x, B_y), textcoords="offset points", xytext=(8, 6), fontsize=12)

# Стрелка курса
arrow_len = R * 0.6
ax.arrow(A_x, A_y,
         math.cos(heading) * arrow_len,
         math.sin(heading) * arrow_len,
         head_width=0.25, color="green")

ax.set_title("Кратчайший маршрут самолёта из A в B")
ax.autoscale()
ax.margins(0.15)
plt.show()
