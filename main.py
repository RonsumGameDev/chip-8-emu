import time
import sys
from chip8 import Chip8
from display import Display

CPU_HZ = 700
DISPLAY_HZ = 60
TIMER_HZ = 60

CPU_DELAY = int(1000 / CPU_HZ)
DISPLAY_DELAY = 1 / DISPLAY_HZ
TIMER_DELAY = 1 / TIMER_HZ

chip = Chip8()
chip.load_rom(f"roms/{sys.argv[1]}.ch8")

display = Display(chip)

last_timer = time.perf_counter()
last_display = time.perf_counter()


def emulate():
    global last_timer, last_display

    chip.cycle()

    now = time.perf_counter()

    # Update timers
    if now - last_timer >= TIMER_DELAY:
        chip.update_timers()
        last_timer = now

    # Draw at 60 FPS
    if chip.draw_flag and (now - last_display >= DISPLAY_DELAY):
        display.draw(chip.display)
        chip.draw_flag = False
        last_display = now

    display.root.after(CPU_DELAY, emulate)


emulate()
display.root.mainloop()