from pathlib import Path
import random

FONTSET = [
    # 0
    0xF0, 0x90, 0x90, 0x90, 0xF0,

    # 1
    0x20, 0x60, 0x20, 0x20, 0x70,

    # 2
    0xF0, 0x10, 0xF0, 0x80, 0xF0,

    # 3
    0xF0, 0x10, 0xF0, 0x10, 0xF0,

    # 4
    0x90, 0x90, 0xF0, 0x10, 0x10,

    # 5
    0xF0, 0x80, 0xF0, 0x10, 0xF0,

    # 6
    0xF0, 0x80, 0xF0, 0x90, 0xF0,

    # 7
    0xF0, 0x10, 0x20, 0x40, 0x40,

    # 8
    0xF0, 0x90, 0xF0, 0x90, 0xF0,

    # 9
    0xF0, 0x90, 0xF0, 0x10, 0xF0,

    # A
    0xF0, 0x90, 0xF0, 0x90, 0x90,

    # B
    0xE0, 0x90, 0xE0, 0x90, 0xE0,

    # C
    0xF0, 0x80, 0x80, 0x80, 0xF0,

    # D
    0xE0, 0x90, 0x90, 0x90, 0xE0,

    # E
    0xF0, 0x80, 0xF0, 0x80, 0xF0,

    # F
    0xF0, 0x80, 0xF0, 0x80, 0x80,
]

class Chip8:

    def __init__(self):
        self.reset()

    def reset(self):
        self.memory = [0] * 4096

        self.V = [0] * 16

        self.I = 0

        self.pc = 0x200

        self.opcode = 0

        self.stack = [0] * 16

        self.sp = 0

        self.delay_timer = 0
        self.sound_timer = 0

        self.display = [[0] * 64 for _ in range(32)]

        self.keys = [False] * 16

        self.draw_flag = False
        
        for i, byte in enumerate(FONTSET):
            self.memory[0x50 + i] = byte

        
    def load_rom(self, rom_path):
        with open(rom_path, "rb") as rom:
            data = rom.read()

        for i, byte in enumerate(data):
            self.memory[0x200 + i] = byte

    def cycle(self):
        self.fetch()
        self.decode()
    
    def fetch(self):
        self.opcode = ((self.memory[self.pc] << 8) | self.memory[self.pc + 1])

    def decode(self):
        x = (self.opcode & 0x0F00) >> 8
        y = (self.opcode & 0x00F0) >> 4

        n = self.opcode & 0x000F
        nn = self.opcode & 0x00FF
        nnn = self.opcode & 0x0FFF


        match self.opcode & 0xF000:
            case 0x0000:
                match self.opcode:
                    case 0x00E0:
                        self.display = [[0] * 64 for _ in range(32)]
                        self.draw_flag = True
                        self.pc += 2

                    case 0x00EE:
                        self.sp -= 1
                        self.pc = self.stack[self.sp]
                        self.pc += 2

                    case _:
                        raise ValueError(f"Unknown 0x0000 opcode: {self.opcode:04X}")

            case 0x1000:
                self.pc = nnn

            case 0x2000:
                self.stack[self.sp] = self.pc
                self.sp += 1
                self.pc = nnn

            case 0x3000:
                if(self.V[x] == nn):
                    self.pc += 4
                else:
                    self.pc += 2
            case 0x4000:
                if self.V[x] != nn:
                    self.pc += 4
                else:
                    self.pc += 2
            case 0x5000:
                if n == 0:
                    if self.V[x] == self.V[y]:
                        self.pc += 4
                    else:
                        self.pc += 2
            case 0x6000:
                self.V[x] = nn
                self.pc += 2

            case 0x7000:
                self.V[x] = (self.V[x] + nn) & 0xFF
                self.pc += 2

            case 0x8000:
                match n:
                    case 0x0:
                        self.V[x] = self.V[y]
                        self.pc += 2

                    case 0x1:
                        self.V[x] |= self.V[y]
                        self.pc += 2

                    case 0x2:
                        self.V[x] &= self.V[y]
                        self.pc += 2

                    case 0x3:
                        self.V[x] ^= self.V[y]
                        self.pc += 2

                    case 0x4:
                        total = self.V[x] + self.V[y]
                        self.V[0xF] = 1 if total > 0xFF else 0
                        self.V[x] = total & 0xFF
                        self.pc += 2

                    case 0x5:
                        self.V[0xF] = 1 if self.V[x] >= self.V[y] else 0
                        self.V[x] = (self.V[x] - self.V[y]) & 0xFF
                        self.pc += 2

                    case 0x6:
                        self.V[0xF] = self.V[x] & 1
                        self.V[x] >>= 1
                        self.pc += 2

                    case 0x7:
                        self.V[0xF] = 1 if self.V[y] >= self.V[x] else 0
                        self.V[x] = (self.V[y] - self.V[x]) & 0xFF
                        self.pc += 2

                    case 0xE:
                        self.V[0xF] = (self.V[x] >> 7) & 1
                        self.V[x] = (self.V[x] << 1) & 0xFF
                        self.pc += 2    

            case 0x9000:
                if n == 0:
                    if(self.V[x] != self.V[y]):
                        self.pc += 4
                    else:
                        self.pc += 2

            case 0xA000:
                self.I = nnn
                self.pc += 2

            case 0xB000:
                self.pc = nnn + self.V[0]
            case 0xC000:
                self.V[x] = random.randint(0, 255) & nn
                self.pc += 2

            case 0xD000:
                self.V[0xF] = 0

                for row in range(n):
                    sprite = self.memory[self.I + row]

                    for col in range(8):
                        pixel = (sprite >> (7 - col)) & 1

                        if pixel:
                            x_pos = (self.V[x] + col) % 64
                            y_pos = (self.V[y] + row) % 32

                            if self.display[y_pos][x_pos]:
                                self.V[0xF] = 1

                            self.display[y_pos][x_pos] ^= 1 

                self.draw_flag = True
                self.pc += 2

            case 0xE000:
                match nn:
                    case 0x9E:
                        if self.keys[self.V[x]]:
                            self.pc += 4
                        else:
                            self.pc += 2
                    case 0xA1:
                        if not self.keys[self.V[x]]:
                            self.pc += 4
                        else:
                            self.pc += 2
            case 0xF000:
                match nn:
                    case 0x07:
                        self.V[x] = self.delay_timer
                        self.pc += 2
                    
                    case 0x15:
                        self.delay_timer = self.V[x]
                        self.pc += 2

                    case 0x18:
                        self.sound_timer = self.V[x]
                        self.pc += 2

                    case 0x1E:
                        self.I += self.V[x]
                        self.pc += 2

                    case 0x29:
                        self.I = 0x50 + (self.V[x] * 5)
                        self.pc += 2

                    case 0x33:
                        value = self.V[x]

                        self.memory[self.I] = value // 100
                        self.memory[self.I + 1] = (value // 10) % 10
                        self.memory[self.I + 2] = value % 10

                        self.pc += 2

                    case 0x55:
                        for i in range(x + 1):
                            self.memory[self.I + i] = self.V[i]

                        self.pc += 2

                    case 0x65:
                        for i in range(x + 1):
                            self.V[i] = self.memory[self.I + i]

                        self.pc += 2

                    case 0x0A:
                        for i in range(16):
                            if self.keys[i]:
                                self.V[x] = i
                                self.pc += 2
                                break


            case _:
                raise ValueError(f"Unknown opcode: {self.opcode:04X}")
            
    def update_timers(self):

        if self.delay_timer > 0:
            self.delay_timer -= 1

        if self.sound_timer > 0:
            self.sound_timer -= 1
