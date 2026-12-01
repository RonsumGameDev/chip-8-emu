import tkinter as tk

PIXEL_SIZE = 15
SCREEN_WIDTH = 64
SCREEN_HEIGHT = 32

KEYMAP = {
    "1": 0x1,
    "2": 0x2,
    "3": 0x3,
    "4": 0xC,

    "q": 0x4,
    "w": 0x5,
    "e": 0x6,
    "r": 0xD,

    "a": 0x7,
    "s": 0x8,
    "d": 0x9,
    "f": 0xE,

    "z": 0xA,
    "x": 0x0,
    "c": 0xB,
    "v": 0xF,
}


class Display:

    def __init__(self, chip):

        self.chip = chip

        self.root = tk.Tk()
        self.root.title("CHIP-8 Emulator")

        self.canvas = tk.Canvas(
            self.root,
            width=SCREEN_WIDTH * PIXEL_SIZE,
            height=SCREEN_HEIGHT * PIXEL_SIZE,
            bg="black",
            highlightthickness=0
        )

        self.canvas.pack()

        # Receive keyboard input
        self.canvas.focus_set()

        self.root.bind("<KeyPress>", self.key_press)
        self.root.bind("<KeyRelease>", self.key_release)

        # Create all pixels once
        self.pixels = []

        for y in range(SCREEN_HEIGHT):

            row = []

            for x in range(SCREEN_WIDTH):

                x1 = x * PIXEL_SIZE
                y1 = y * PIXEL_SIZE

                rect = self.canvas.create_rectangle(
                    x1,
                    y1,
                    x1 + PIXEL_SIZE,
                    y1 + PIXEL_SIZE,
                    fill="black",
                    outline=""
                )

                row.append(rect)

            self.pixels.append(row)

    def key_press(self, event):

        key = event.keysym.lower()

        if key in KEYMAP:
            self.chip.keys[KEYMAP[key]] = True

    def key_release(self, event):

        key = event.keysym.lower()

        if key in KEYMAP:
            self.chip.keys[KEYMAP[key]] = False

    def draw(self, screen):

        for y in range(SCREEN_HEIGHT):
            for x in range(SCREEN_WIDTH):

                color = "white" if screen[y][x] else "black"

                self.canvas.itemconfig(
                    self.pixels[y][x],
                    fill=color
                )

        self.root.update_idletasks()
        #self.root.update()

    def close(self):
        self.root.destroy()