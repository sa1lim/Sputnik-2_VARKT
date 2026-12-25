import krpc
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import time

# 1. Подключение к игре
conn = krpc.connect(name='Sputnik 2 Telemetry')
vessel = conn.space_center.active_vessel

# 2. Настройка потоков данных (Streams)
# Используем систему отсчёта тела для орбитальной скорости
flight = vessel.flight(vessel.orbit.body.reference_frame)

# Создаём потоки для высоты и скорости
altitude_stream = conn.add_stream(getattr, flight, 'mean_altitude')
speed_stream = conn.add_stream(getattr, flight, 'speed')

# 3. Подготовка графиков
history_time = []
history_alt = []
history_speed = []
start_time = time.time()
MAX_POINTS = 600  # Ограничиваем историю, чтобы график не тормозил

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
fig.suptitle('Sputnik 2: Высота и Скорость')

line_alt, = ax1.plot([], [], 'b-', label='Высота')
ax1.set_ylabel('Высота (м)')
ax1.grid(True)
ax1.legend(loc='upper left')

line_speed, = ax2.plot([], [], 'r-', label='Скорость')
ax2.set_ylabel('Скорость (м/с)')
ax2.set_xlabel('Время (сек)')
ax2.grid(True)
ax2.legend(loc='upper left')

def init():
    ax1.set_xlim(0, 60)
    ax1.set_ylim(0, 1000)
    ax2.set_xlim(0, 60)
    ax2.set_ylim(0, 100)
    return line_alt, line_speed

def update(frame):
    current_time = time.time() - start_time
    
    # Читаем данные из потоков
    alt = altitude_stream()
    spd = speed_stream()
    
    history_time.append(current_time)
    history_alt.append(alt)
    history_speed.append(spd)
    
    # Обрезаем старые данные
    if len(history_time) > MAX_POINTS:
        history_time.pop(0)
        history_alt.pop(0)
        history_speed.pop(0)
    
    # Обновляем линии
    line_alt.set_data(history_time, history_alt)
    line_speed.set_data(history_time, history_speed)
    
    # Динамически меняем масштаб осей
    ax1.set_xlim(max(0, history_time[0] - 5), history_time[-1] + 5)
    ax2.set_xlim(max(0, history_time[0] - 5), history_time[-1] + 5)
    
    if history_alt:
        ax1.set_ylim(0, max(history_alt) * 1.1 + 10)
    if history_speed:
        ax2.set_ylim(0, max(history_speed) * 1.1 + 10)
        
    return line_alt, line_speed

# 4. Запуск анимации (обновление каждые 100 мс)
ani = animation.FuncAnimation(fig, update, init_func=init, interval=100, blit=False, cache_frame_data=False)

plt.tight_layout()
plt.show()