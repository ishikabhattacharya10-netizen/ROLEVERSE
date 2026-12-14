

import json
import math
import random
import tkinter as tk
from tkinter import messagebox

SAVE_FILE = "roleverse_history.json"


class Roleverse:
    WIDTH = 1000
    HEIGHT = 700
    WORLD_LIMIT = 620

    def __init__(self, root):
        self.root = root
        self.root.title("ROLEVERSE - 3D Solo Adventure")
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.root.minsize(800, 600)
        self.root.configure(bg="#082c4c")

        self.history = self.load_history()
        self.role = "Explorer"
        self.screen = "menu"
        self.keys_down = set()
        self.player_x = 0.0
        self.player_y = 0.0
        self.crystals = []
        self.collected = 0
        self.running = False
        self.animation_phase = 0.0
        self.menu_frame = None
        self.game_frame = None
        self.canvas = None
        self.status_label = None

        self.root.bind("<KeyPress>", self.key_down)
        self.root.bind("<KeyRelease>", self.key_up)
        self.root.bind("<Escape>", lambda event: self.show_menu())

        self.show_menu()

    # ---------------------- SAVE DATA ----------------------

    def load_history(self):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def save_history(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as file:
                json.dump(self.history, file, indent=2)
        except OSError:
            messagebox.showwarning(
                "Save warning",
                "The game could not save history in this folder."
            )

    # ---------------------- SCREEN HELPERS ----------------------

    def clear_screen(self):
        self.running = False
        self.keys_down.clear()
        for widget in self.root.winfo_children():
            widget.destroy()
        self.menu_frame = None
        self.game_frame = None
        self.canvas = None

    def make_title(self, parent, title, subtitle=""):
        tk.Label(
            parent, text=title, font=("Arial", 36, "bold"),
            fg="#48f5ef", bg="#087da8"
        ).pack(pady=(22, 5))
        if subtitle:
            tk.Label(
                parent, text=subtitle, font=("Arial", 13),
                fg="white", bg="#087da8"
            ).pack(pady=(0, 18))

    def make_button(self, parent, text, command, width=25):
        return tk.Button(
            parent, text=text, command=command, width=width,
            font=("Arial", 13, "bold"),
            bg="#06365f", fg="white",
            activebackground="#12a9c2", activeforeground="white",
            relief="raised", bd=3, cursor="hand2",
            padx=12, pady=8
        )

    # ---------------------- MAIN MENU ----------------------

    def show_menu(self):
        self.clear_screen()
        self.screen = "menu"
        self.root.configure(bg="#087da8")

        frame = tk.Frame(self.root, bg="#087da8")
        frame.pack(expand=True, fill="both")
        self.menu_frame = frame

        self.make_title(
            frame, "ROLEVERSE", "3D SOLO ADVENTURE"
        )
        tk.Label(
            frame,
            text="Choose a role. Explore the town. Complete missions.",
            font=("Arial", 13), fg="white", bg="#087da8"
        ).pack(pady=(0, 24))

        self.make_button(frame, "PLAY GAME", self.show_role_menu).pack(pady=7)
        self.make_button(frame, "GAME HISTORY", self.show_history).pack(pady=7)
        self.make_button(frame, "CREATE YOUR OWN ROLE", self.create_role).pack(pady=7)
        self.make_button(frame, "EXIT", self.root.destroy).pack(pady=7)

        tk.Label(
            frame, text="Made with Python 3.15",
            font=("Arial", 10), fg="#d9faff", bg="#087da8"
        ).pack(side="bottom", pady=18)

    def show_role_menu(self):
        self.clear_screen()
        self.screen = "roles"
        self.root.configure(bg="#087da8")

        frame = tk.Frame(self.root, bg="#087da8")
        frame.pack(expand=True)
        self.make_title(frame, "CHOOSE YOUR ROLE", "Your adventure starts here")
        self.make_button(
            frame, "EXPLORER", lambda: self.start_game("Explorer")
        ).pack(pady=8)
        self.make_button(
            frame, "DETECTIVE", lambda: self.start_game("Detective")
        ).pack(pady=8)
        self.make_button(
            frame, "BUILDER", lambda: self.start_game("Builder")
        ).pack(pady=8)
        self.make_button(frame, "BACK TO MENU", self.show_menu).pack(pady=18)

    def create_role(self):
        self.clear_screen()
        self.screen = "create_role"
        self.root.configure(bg="#087da8")

        frame = tk.Frame(self.root, bg="#087da8")
        frame.pack(expand=True)
        self.make_title(frame, "CREATE YOUR OWN ROLE", "Give your character a name")

        entry = tk.Entry(frame, font=("Arial", 16), justify="center", width=25)
        entry.pack(pady=18)
        entry.focus_set()

        def begin():
            name = entry.get().strip() or "Adventurer"
            self.start_game(name[:24])

        self.make_button(frame, "START ADVENTURE", begin).pack(pady=8)
        self.make_button(frame, "BACK TO MENU", self.show_menu).pack(pady=8)
        entry.bind("<Return>", lambda event: begin())

    def show_history(self):
        self.clear_screen()
        self.screen = "history"
        self.root.configure(bg="#087da8")

        frame = tk.Frame(self.root, bg="#087da8")
        frame.pack(expand=True, fill="both", padx=30, pady=20)
        self.make_title(frame, "GAME HISTORY", "Your completed adventures")

        if not self.history:
            history_text = "No adventures yet.\nComplete your first mission!"
        else:
            lines = []
            for item in self.history[-12:][::-1]:
                lines.append(
                    f'{item.get("role", "Adventurer")}  |  '
                    f'{item.get("crystals", 0)} crystals'
                )
            history_text = "\n".join(lines)

        tk.Label(
            frame, text=history_text, font=("Arial", 15),
            fg="white", bg="#087da8", justify="center"
        ).pack(expand=True)
        self.make_button(frame, "BACK TO MENU", self.show_menu).pack(pady=20)

    # ---------------------- GAME WORLD ----------------------

    def start_game(self, role):
        self.clear_screen()
        self.screen = "game"
        self.role = role
        self.collected = 0
        self.player_x = 0.0
        self.player_y = 0.0
        self.keys_down.clear()

        # Different role = different mission, items and locations.
        missions = {
            "Explorer": {
                "label": "ANCIENT CRYSTALS", "singular": "crystal",
                "icon": "◆", "color": "#42f5ef",
                "goal": "Find 3 ancient crystals",
                "positions": [[-210.0, -80.0], [210.0, -100.0], [0.0, 240.0]]
            },
            "Detective": {
                "label": "HIDDEN CLUES", "singular": "clue",
                "icon": "?", "color": "#ffe45c",
                "goal": "Investigate 3 hidden clues",
                "positions": [[-330.0, 180.0], [290.0, 220.0], [180.0, -260.0]]
            },
            "Builder": {
                "label": "BUILDING MATERIALS", "singular": "material",
                "icon": "▰", "color": "#ffad5c",
                "goal": "Collect 3 building materials",
                "positions": [[-390.0, -260.0], [370.0, -260.0], [0.0, 330.0]]
            }
        }
        mission = missions.get(role, {
            "label": "ADVENTURE TOKENS", "singular": "token",
            "icon": "★", "color": "#f7a8ff",
            "goal": "Find 3 adventure tokens",
            "positions": [[-250.0, 220.0], [250.0, 180.0], [0.0, -300.0]]
        })
        self.mission_label = mission["label"]
        self.mission_singular = mission["singular"]
        self.mission_icon = mission["icon"]
        self.mission_color = mission["color"]
        self.mission_goal = mission["goal"]
        self.crystals = [position[:] for position in mission["positions"]]

        self.root.configure(bg="#91d8f2")
        top = tk.Frame(self.root, bg="#073b61")
        top.pack(fill="x")
        self.status_label = tk.Label(
            top, text=self.status_text(), font=("Arial", 12, "bold"),
            fg="white", bg="#073b61", pady=10
        )
        self.status_label.pack(side="left", padx=14)
        tk.Button(
            top, text="MAIN MENU", command=self.show_menu,
            font=("Arial", 10, "bold"), bg="#0b6685",
            fg="white", cursor="hand2"
        ).pack(side="right", padx=12, pady=5)

        self.canvas = tk.Canvas(
            self.root, width=self.WIDTH, height=self.HEIGHT - 45,
            highlightthickness=0, bg="#91d8f2"
        )
        self.canvas.pack(fill="both", expand=True)
        self.root.focus_force()
        self.running = True
        self.draw_game()
        self.game_loop()

    def status_text(self):
        return (
            f"ROLE: {self.role}     "
            f"{self.mission_label}: {self.collected}/3     "
            "MOVE: WASD / ARROWS     ACTION: E"
        )

    def project(self, world_x, world_y):
        """Simple perspective-style camera centered on the player."""
        screen_x = self.WIDTH / 2 + (world_x - self.player_x)
        screen_y = 385 + (world_y - self.player_y) * 0.72
        return screen_x, screen_y

    def draw_cube_building(self, x, y, width, depth, height, color):
        sx, sy = self.project(x, y)
        w = width
        d = depth * 0.45
        h = height

        # Front wall
        self.canvas.create_polygon(
            sx - w/2, sy - h,
            sx + w/2, sy - h,
            sx + w/2, sy,
            sx - w/2, sy,
            fill=color, outline="#4a403c", width=2
        )
        # Side wall
        side = self.darken(color)
        self.canvas.create_polygon(
            sx + w/2, sy - h,
            sx + w/2 + d, sy - h - d*0.45,
            sx + w/2 + d, sy - d*0.45,
            sx + w/2, sy,
            fill=side, outline="#4a403c", width=2
        )
        # Roof
        self.canvas.create_polygon(
            sx - w/2, sy - h,
            sx + w/2, sy - h,
            sx + w/2 + d, sy - h - d*0.45,
            sx - w/2 + d, sy - h - d*0.45,
            fill="#873f35", outline="#4a302b", width=2
        )
        # Door and windows
        self.canvas.create_rectangle(
            sx - 12, sy - 43, sx + 12, sy,
            fill="#68402c", outline="#40291e"
        )
        self.canvas.create_rectangle(
            sx - w/2 + 12, sy - h + 25,
            sx - w/2 + 38, sy - h + 53,
            fill="#9deaff", outline="#355d70", width=2
        )

    @staticmethod
    def darken(hex_color):
        try:
            r = int(hex_color[1:3], 16)
            g = int(hex_color[3:5], 16)
            b = int(hex_color[5:7], 16)
            return "#{:02x}{:02x}{:02x}".format(
                int(r * 0.72), int(g * 0.72), int(b * 0.72)
            )
        except (ValueError, TypeError):
            return "#777777"

    def draw_tree(self, x, y):
        sx, sy = self.project(x, y)
        self.canvas.create_rectangle(
            sx - 8, sy - 45, sx + 8, sy,
            fill="#80502d", outline="#5b381f"
        )
        self.canvas.create_oval(
            sx - 35, sy - 105, sx + 35, sy - 35,
            fill="#168344", outline="#0b6330", width=2
        )
        self.canvas.create_oval(
            sx - 23, sy - 125, sx + 23, sy - 75,
            fill="#25a653", outline="#0b6330", width=2
        )

    def draw_background(self):
        # Sky
        self.canvas.create_rectangle(
            0, 0, self.WIDTH, 270, fill="#75c9ef", outline=""
        )
        # Sun
        self.canvas.create_oval(
            815, 45, 910, 140, fill="#ffe78a", outline=""
        )
        # Soft clouds
        for cx, cy in [(150, 90), (480, 65), (690, 145)]:
            self.canvas.create_oval(
                cx-45, cy-18, cx+35, cy+18,
                fill="#f5fcff", outline=""
            )
            self.canvas.create_oval(
                cx-15, cy-32, cx+45, cy+20,
                fill="#f5fcff", outline=""
            )

        # Distant green hills
        self.canvas.create_oval(
            -180, 190, 420, 440, fill="#68b978", outline=""
        )
        self.canvas.create_oval(
            330, 180, 1120, 455, fill="#5bad70", outline=""
        )

        # Grass ground
        self.canvas.create_rectangle(
            0, 300, self.WIDTH, self.HEIGHT,
            fill="#6dbb68", outline=""
        )

        # Main road, with perspective-like edges
        self.canvas.create_polygon(
            385, 290, 615, 290, 920, 655, 80, 655,
            fill="#4c535b", outline=""
        )
        # Road center dashes
        for i in range(6):
            yy = 330 + i * 62
            half = 4 + i * 2
            self.canvas.create_polygon(
                500-half, yy, 500+half, yy,
                500+half+3, yy+28, 500-half-3, yy+28,
                fill="#f7e9a5", outline=""
            )

    def draw_game(self):
        if not self.canvas or not self.running:
            return
        self.canvas.delete("all")
        self.draw_background()

        # Buildings on both sides of the road.
        buildings = [
            (-330, -100, 100, 80, 135, "#e9a34e"),
            (-250, 100, 115, 90, 165, "#e77b65"),
            (-390, 260, 110, 85, 145, "#8eaddb"),
            (330, -120, 110, 90, 155, "#d7a0c8"),
            (250, 100, 120, 95, 175, "#e9c66d"),
            (390, 270, 110, 85, 145, "#8db6d8"),
        ]
        for building in buildings:
            self.draw_cube_building(*building)

        # Trees and shrubs.
        for tx, ty in [
            (-420, -20), (-420, 170), (-350, 370),
            (420, 0), (420, 180), (350, 390),
            (-120, 440), (120, 440)
        ]:
            self.draw_tree(tx, ty)

        # Draw each role's own mission objects.
        self.animation_phase += 0.12
        for index, (cx, cy) in enumerate(self.crystals):
            sx, sy = self.project(cx, cy)
            pulse = math.sin(self.animation_phase + index) * 4
            self.canvas.create_oval(
                sx-24-pulse, sy-9, sx+24+pulse, sy+9,
                fill="#397f7d", outline=""
            )
            self.canvas.create_oval(
                sx-20, sy-42-pulse, sx+20, sy-2,
                fill=self.mission_color, outline="white", width=2
            )
            self.canvas.create_text(
                sx, sy-22-pulse, text=self.mission_icon,
                fill="#17364a", font=("Arial", 20, "bold")
            )
            self.canvas.create_text(
                sx, sy-58-pulse, text=self.mission_singular.upper(),
                fill="white", font=("Arial", 9, "bold")
            )

        # Player shadow and character.
        px, py = self.project(self.player_x, self.player_y)
        self.canvas.create_oval(
            px-22, py-7, px+22, py+8, fill="#3d7548", outline=""
        )
        self.canvas.create_oval(
            px-17, py-60, px+17, py-27,
            fill="#ffc89c", outline="#714a35", width=2
        )
        self.canvas.create_rectangle(
            px-18, py-32, px+18, py+1,
            fill="#164fbd", outline="#103a80", width=2
        )
        self.canvas.create_line(
            px-10, py+1, px-13, py+18, fill="#26354d", width=6
        )
        self.canvas.create_line(
            px+10, py+1, px+13, py+18, fill="#26354d", width=6
        )

        self.canvas.create_text(
            500, 28, text=f"{self.role}  |  {self.mission_goal}",
            fill="white", font=("Arial", 15, "bold")
        )
        self.canvas.create_text(
            500, self.HEIGHT-75,
            text=f"WASD / ARROWS: MOVE       E: {self.mission_singular.upper()}       ESC: MENU",
            fill="white", font=("Arial", 12, "bold")
        )

    # ---------------------- MOVEMENT AND MISSIONS ----------------------

    def key_down(self, event):
        key = event.keysym.lower()
        self.keys_down.add(key)
        if key == "e":
            self.collect_crystal()

    def key_up(self, event):
        self.keys_down.discard(event.keysym.lower())

    def game_loop(self):
        if not self.running or self.screen != "game":
            return

        speed = 7
        if "w" in self.keys_down or "up" in self.keys_down:
            self.player_y -= speed
        if "s" in self.keys_down or "down" in self.keys_down:
            self.player_y += speed
        if "a" in self.keys_down or "left" in self.keys_down:
            self.player_x -= speed
        if "d" in self.keys_down or "right" in self.keys_down:
            self.player_x += speed

        self.player_x = max(-560, min(560, self.player_x))
        self.player_y = max(-500, min(500, self.player_y))

        self.draw_game()
        self.root.after(30, self.game_loop)

    def collect_crystal(self):
        if self.screen != "game" or not self.running:
            return

        for crystal in self.crystals[:]:
            distance = math.hypot(
                crystal[0] - self.player_x,
                crystal[1] - self.player_y
            )
            if distance < 65:
                self.crystals.remove(crystal)
                self.collected += 1
                if self.status_label:
                    self.status_label.config(text=self.status_text())
                if self.collected >= 3:
                    self.finish_mission()
                return

    def finish_mission(self):
        self.running = False
        self.history.append({
            "role": self.role,
            "crystals": self.collected,
            "mission": self.mission_goal
        })
        self.save_history()
        self.clear_screen()
        self.screen = "complete"
        self.root.configure(bg="#087da8")

        frame = tk.Frame(self.root, bg="#087da8")
        frame.pack(expand=True)
        self.make_title(
            frame, "MISSION COMPLETE!",
            f"Congratulations, {self.role}! You completed: {self.mission_goal}."
        )
        self.make_button(
            frame, "PLAY AGAIN", lambda: self.start_game(self.role)
        ).pack(pady=10)
        self.make_button(frame, "MAIN MENU", self.show_menu).pack(pady=10)


def main():
    root = tk.Tk()
    Roleverse(root)
    root.mainloop()


if __name__ == "__main__":
    main()