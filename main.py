import pygame
import random
import sys
import math
import os
from collections import deque

# ==============================================================================
# КОНСТАНТЫ И НАСТРОЙКИ
# ==============================================================================

# Размеры окна
WINDOW_WIDTH = 540
WINDOW_HEIGHT = 700

# Настройки сетки судоку
GRID_SIZE = 9
CELL_SIZE = 60
GRID_MARGIN = 10

# Настройки шрифтов
FONT_SIZE_MAIN = 36
FONT_SIZE_SMALL = 16
FONT_SIZE_PENCIL = 12

# Цветовая палитра
COLORS = {
    'background': (10, 10, 40),
    'star_white': (255, 255, 255),
    'star_yellow': (255, 255, 200),
    'nebula_purple': (100, 50, 150),
    'nebula_blue': (50, 100, 200),
    'grid_lines': (80, 120, 200),
    'player_number': (0, 255, 255),
    'given_number': (255, 255, 0),
    'error': (255, 100, 100),
    'selected_cell': (100, 200, 255, 100),
    'highlight': (50, 150, 255, 80),
    'button_normal': (30, 70, 150),
    'button_hover': (50, 100, 200),
    'pencil_marks': (150, 150, 255, 180),
    'ui_background': (0, 0, 0, 180)
}

# Уровни сложности (количество заполненных клеток)
DIFFICULTY_LEVELS = {
    "ЛЁГКИЙ": 35,
    "СРЕДНИЙ": 30, 
    "СЛОЖНЫЙ": 25,
    "ЭКСПЕРТ": 20
}

# Инициализация Pygame
pygame.init()

# Попытка загрузки иконки
try:
    # Сначала пробуем загрузить из папки с игрой
    icon = pygame.image.load('icon.ico')
    pygame.display.set_icon(icon)
    print("Иконка игры загружена успешно!")
except:
    try:
        # Пробуем альтернативные пути
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_path, 'icon.ico')
        icon = pygame.image.load(icon_path)
        pygame.display.set_icon(icon)
        print("Иконка игры загружена из альтернативного пути!")
    except:
        print("Иконка не найдена, используется стандартная иконка Pygame")
        # Создаем простую иконку программно
        icon_surface = pygame.Surface((32, 32))
        icon_surface.fill(COLORS['nebula_blue'])
        pygame.draw.circle(icon_surface, COLORS['star_yellow'], (16, 16), 12)
        pygame.display.set_icon(icon_surface)

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("КОСМИЧЕСКОЕ СУДОКУ: Навигационная система")
clock = pygame.time.Clock()

# ==============================================================================
# КЛАССЫ ДЛЯ ВИЗУАЛЬНЫХ ЭФФЕКТОВ
# ==============================================================================

class Star:
    """Класс для создания анимированных звезд на фоне"""
    
    def __init__(self):
        self.x = random.randint(0, WINDOW_WIDTH)
        self.y = random.randint(0, WINDOW_HEIGHT)
        self.size = random.uniform(0.5, 2.5)
        self.speed = random.uniform(0.1, 0.5)
        self.brightness = random.uniform(0.3, 1.0)
        self.twinkle_speed = random.uniform(0.01, 0.05)
        self.twinkle_offset = random.uniform(0, math.pi * 2)
        
    def update(self):
        """Обновление позиции звезды"""
        self.y += self.speed
        if self.y > WINDOW_HEIGHT:
            self.y = 0
            self.x = random.randint(0, WINDOW_WIDTH)
            
    def draw(self, surface):
        """Отрисовка звезды с мерцанием"""
        current_brightness = self.brightness * (0.7 + 0.3 * math.sin(
            pygame.time.get_ticks() * self.twinkle_speed + self.twinkle_offset
        ))
        color_value = int(255 * current_brightness)
        color = (color_value, color_value, color_value)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.size)


class Nebula:
    """Класс для создания туманностей на фоне"""
    
    def __init__(self):
        self.points = []
        self.color = random.choice([COLORS['nebula_purple'], COLORS['nebula_blue']])
        self.alpha = random.randint(20, 60)
        self.speed = random.uniform(0.05, 0.2)
        self.drift_x = random.uniform(-0.5, 0.5)
        self.drift_y = random.uniform(-0.5, 0.5)
        
        self._generate_shape()
        
    def _generate_shape(self):
        """Генерация случайной формы туманности"""
        center_x = random.randint(100, WINDOW_WIDTH - 100)
        center_y = random.randint(100, WINDOW_HEIGHT - 100)
        radius = random.randint(50, 150)
        points_count = random.randint(8, 15)
        
        for i in range(points_count):
            angle = 2 * math.pi * i / points_count
            variance = random.uniform(0.7, 1.3)
            x = center_x + math.cos(angle) * radius * variance
            y = center_y + math.sin(angle) * radius * variance
            self.points.append((x, y))
            
    def update(self):
        """Обновление позиции туманности"""
        for i in range(len(self.points)):
            x, y = self.points[i]
            self.points[i] = (x + self.drift_x, y + self.drift_y)
            
    def draw(self, surface):
        """Отрисовка туманности"""
        nebula_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(nebula_surface, (*self.color, self.alpha), self.points)
        surface.blit(nebula_surface, (0, 0))


class Button:
    """Класс для интерактивных кнопок"""
    
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False
        
    def draw(self, surface):
        """Отрисовка кнопки"""
        color = COLORS['button_hover'] if self.hovered else COLORS['button_normal']
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['star_white'], self.rect, 2, border_radius=8)
        
        font = pygame.font.SysFont('consolas', 20)
        text_surf = font.render(self.text, True, COLORS['star_white'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        """Проверка наведения курсора на кнопку"""
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered
        
    def check_click(self, pos):
        """Проверка клика по кнопке"""
        return self.rect.collidepoint(pos)

# ==============================================================================
# ОСНОВНОЙ КЛАСС ИГРЫ
# ==============================================================================

class CosmicSudoku:
    """Основной класс игры Космическое Судоку"""
    
    def __init__(self, difficulty="СРЕДНИЙ"):
        self._initialize_game_state(difficulty)
        self._create_background_elements()
        self._create_ui_buttons()
        
    def _initialize_game_state(self, difficulty):
        """Инициализация игрового состояния"""
        # Игровые поля
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.solution = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.original = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.pencil_marks = [[set() for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # Состояние игры
        self.selected = None
        self.pencil_mode = False
        self.errors = 0
        self.completed = False
        self.difficulty = difficulty
        
        # Таймер и подсказки
        self.start_time = pygame.time.get_ticks()
        self.hint_count = 3
        
        # Генерация игрового поля
        self.generate_puzzle()
    
    def _create_background_elements(self):
        """Создание фоновых элементов (звезды, туманности)"""
        self.stars = [Star() for _ in range(150)]
        self.nebulae = [Nebula() for _ in range(3)]
    
    def _create_ui_buttons(self):
        """Создание кнопок интерфейса"""
        button_width = 120
        button_height = 40
        button_margin = 10
        start_y = GRID_SIZE * CELL_SIZE + 20
        
        self.buttons = [
            Button(WINDOW_WIDTH//2 - button_width - button_margin, start_y, 
                  button_width, button_height, "РЕЖИМ КАРАНДАША", self.toggle_pencil),
            Button(WINDOW_WIDTH//2 + button_margin, start_y, 
                  button_width, button_height, "ПОДСКАЗКА", self.use_hint),
            Button(WINDOW_WIDTH//2 - button_width//2, start_y + button_height + button_margin, 
                  button_width, button_height, "НОВАЯ ИГРА", self.new_game),
            Button(20, start_y, 
                  button_width, button_height, "УРОВЕНЬ", self.change_difficulty)
        ]

    # ==========================================================================
    # ОСНОВНЫЕ МЕТОДЫ ИГРЫ
    # ==========================================================================

    def toggle_pencil(self):
        """Переключение режима карандаша"""
        self.pencil_mode = not self.pencil_mode
        
    def use_hint(self):
        """Использование подсказки"""
        if (self.hint_count > 0 and self.selected and not self.completed):
            row, col = self.selected
            if self.grid[row][col] == 0 and not self.original[row][col]:
                self.grid[row][col] = self.solution[row][col]
                self.pencil_marks[row][col].clear()
                self.hint_count -= 1
                
                if self.check_completion():
                    self.completed = True
                    
    def new_game(self):
        """Начало новой игры"""
        self.__init__(self.difficulty)
        
    def change_difficulty(self):
        """Смена уровня сложности"""
        difficulties = list(DIFFICULTY_LEVELS.keys())
        current_index = difficulties.index(self.difficulty)
        next_index = (current_index + 1) % len(difficulties)
        self.difficulty = difficulties[next_index]
        self.new_game()

    # ==========================================================================
    # ЛОГИКА ГЕНЕРАЦИИ СУДОКУ
    # ==========================================================================

    def generate_puzzle(self):
        """Генерация нового пазла судоку"""
        # Сначала создаем полное решение
        self.solve_grid()
        
        # Копируем решение в игровое поле
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                self.grid[i][j] = self.solution[i][j]
                self.original[i][j] = True
        
        # Удаляем клетки в зависимости от сложности
        self._remove_cells_for_difficulty()
    
    def _remove_cells_for_difficulty(self):
        """Удаление клеток в соответствии с уровнем сложности"""
        filled_cells = DIFFICULTY_LEVELS[self.difficulty]
        cells_to_remove = GRID_SIZE * GRID_SIZE - filled_cells
        removed = 0
        
        while removed < cells_to_remove:
            row = random.randint(0, GRID_SIZE - 1)
            col = random.randint(0, GRID_SIZE - 1)
            
            if self.grid[row][col] != 0:
                self.grid[row][col] = 0
                self.original[row][col] = False
                removed += 1
    
    def is_valid(self, grid, row, col, num):
        """Проверка допустимости числа в клетке"""
        # Проверка строки
        for x in range(GRID_SIZE):
            if grid[row][x] == num:
                return False
        
        # Проверка столбца
        for x in range(GRID_SIZE):
            if grid[x][col] == num:
                return False
        
        # Проверка квадрата 3x3
        start_row, start_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(3):
            for j in range(3):
                if grid[i + start_row][j + start_col] == num:
                    return False
        
        return True
    
    def solve_grid(self):
        """Решение сетки судоку с помощью backtracking"""
        find = self._find_empty_cell(self.solution)
        if not find:
            return True
        
        row, col = find
        
        # Пробуем числа в случайном порядке для разнообразия
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        for num in numbers:
            if self.is_valid(self.solution, row, col, num):
                self.solution[row][col] = num
                
                if self.solve_grid():
                    return True
                
                # Backtrack
                self.solution[row][col] = 0
        
        return False
    
    def _find_empty_cell(self, grid):
        """Поиск пустой клетки в сетке"""
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if grid[i][j] == 0:
                    return (i, j)
        return None

    # ==========================================================================
    # ИГРОВАЯ ЛОГИКА
    # ==========================================================================

    def place_number(self, row, col, num):
        """Размещение числа в клетке"""
        if not self.original[row][col] and not self.completed:
            if self.pencil_mode:
                self._handle_pencil_mode(row, col, num)
            else:
                self._handle_normal_mode(row, col, num)
    
    def _handle_pencil_mode(self, row, col, num):
        """Обработка ввода в режиме карандаша"""
        if num in self.pencil_marks[row][col]:
            self.pencil_marks[row][col].remove(num)
        else:
            self.pencil_marks[row][col].add(num)
    
    def _handle_normal_mode(self, row, col, num):
        """Обработка ввода в обычном режиме"""
        if self._is_valid_move(row, col, num):
            self.grid[row][col] = num
            self.pencil_marks[row][col].clear()
            
            if self.check_completion():
                self.completed = True
        else:
            # Неправильный ход - временно показываем ошибку
            self.grid[row][col] = num
    
    def _is_valid_move(self, row, col, num):
        """Проверка правильности хода"""
        return num == self.solution[row][col]
    
    def check_completion(self):
        """Проверка завершения игры"""
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if (self.grid[i][j] == 0 or 
                    self.grid[i][j] != self.solution[i][j]):
                    return False
        return True
    
    def is_cell_valid(self, row, col):
        """Проверка валидности клетки"""
        if self.grid[row][col] == 0:
            return True
        
        return self.grid[row][col] == self.solution[row][col]

    # ==========================================================================
    # ОТРИСОВКА И ИНТЕРФЕЙС
    # ==========================================================================

    def draw(self, surface):
        """Основной метод отрисовки игры"""
        self._update_background()
        self._draw_background(surface)
        self._draw_game_grid(surface)
        self._draw_ui(surface)
    
    def _update_background(self):
        """Обновление фоновых элементов"""
        for star in self.stars:
            star.update()
        for nebula in self.nebulae:
            nebula.update()
    
    def _draw_background(self, surface):
        """Отрисовка фона"""
        surface.fill(COLORS['background'])
        for nebula in self.nebulae:
            nebula.draw(surface)
        for star in self.stars:
            star.draw(surface)
    
    def _draw_game_grid(self, surface):
        """Отрисовка игровой сетки"""
        grid_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        
        self._draw_selection_highlight(grid_surface)
        self._draw_grid_lines(grid_surface)
        self._draw_numbers(grid_surface)
        self._draw_pencil_marks(grid_surface)
        
        surface.blit(grid_surface, (0, 0))
    
    def _draw_selection_highlight(self, surface):
        """Отрисовка выделения текущей клетки"""
        if not self.selected:
            return
            
        row, col = self.selected
        cell_rect = pygame.Rect(
            col * CELL_SIZE + GRID_MARGIN,
            row * CELL_SIZE + GRID_MARGIN,
            CELL_SIZE - 2 * GRID_MARGIN,
            CELL_SIZE - 2 * GRID_MARGIN
        )
        pygame.draw.rect(surface, COLORS['selected_cell'], cell_rect)
        
        # Подсветка строки и столбца
        for i in range(GRID_SIZE):
            row_rect = pygame.Rect(
                i * CELL_SIZE + GRID_MARGIN,
                row * CELL_SIZE + GRID_MARGIN,
                CELL_SIZE - 2 * GRID_MARGIN,
                CELL_SIZE - 2 * GRID_MARGIN
            )
            col_rect = pygame.Rect(
                col * CELL_SIZE + GRID_MARGIN,
                i * CELL_SIZE + GRID_MARGIN,
                CELL_SIZE - 2 * GRID_MARGIN,
                CELL_SIZE - 2 * GRID_MARGIN
            )
            highlight_surface = pygame.Surface((CELL_SIZE - 2 * GRID_MARGIN, 
                                              CELL_SIZE - 2 * GRID_MARGIN), pygame.SRCALPHA)
            highlight_surface.fill(COLORS['highlight'])
            surface.blit(highlight_surface, row_rect)
            surface.blit(highlight_surface, col_rect)
    
    def _draw_grid_lines(self, surface):
        """Отрисовка линий сетки"""
        for i in range(0, GRID_SIZE + 1):
            line_width = 3 if i % 3 == 0 else 1
            # Горизонтальные линии
            pygame.draw.line(
                surface, COLORS['grid_lines'],
                (0, i * CELL_SIZE), (WINDOW_WIDTH, i * CELL_SIZE), line_width
            )
            # Вертикальные линии
            pygame.draw.line(
                surface, COLORS['grid_lines'],
                (i * CELL_SIZE, 0), (i * CELL_SIZE, GRID_SIZE * CELL_SIZE), line_width
            )
    
    def _draw_numbers(self, surface):
        """Отрисовка чисел в клетках"""
        font = pygame.font.SysFont('consolas', FONT_SIZE_MAIN)
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] != 0:
                    color = self._get_number_color(row, col)
                    text = font.render(str(self.grid[row][col]), True, color)
                    text_rect = text.get_rect(center=(
                        col * CELL_SIZE + CELL_SIZE // 2,
                        row * CELL_SIZE + CELL_SIZE // 2
                    ))
                    surface.blit(text, text_rect)
    
    def _get_number_color(self, row, col):
        """Определение цвета числа"""
        if self.original[row][col]:
            return COLORS['given_number']
        elif not self.is_cell_valid(row, col):
            return COLORS['error']
        else:
            return COLORS['player_number']
    
    def _draw_pencil_marks(self, surface):
        """Отрисовка карандашных пометок"""
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] == 0 and self.pencil_marks[row][col]:
                    self._draw_single_cell_pencil_marks(surface, row, col)
    
    def _draw_single_cell_pencil_marks(self, surface, row, col):
        """Отрисовка пометок в одной клетке"""
        pencil_font = pygame.font.SysFont('consolas', FONT_SIZE_PENCIL)
        marks = sorted(self.pencil_marks[row][col])
        
        for i, num in enumerate(marks):
            sub_row = (i // 3) * (CELL_SIZE // 3) + FONT_SIZE_PENCIL
            sub_col = (i % 3) * (CELL_SIZE // 3) + FONT_SIZE_PENCIL // 2
            
            text = pencil_font.render(str(num), True, COLORS['pencil_marks'])
            text_rect = text.get_rect(
                topleft=(
                    col * CELL_SIZE + sub_col,
                    row * CELL_SIZE + sub_row
                )
            )
            surface.blit(text, text_rect)
    
    def _draw_ui(self, surface):
        """Отрисовка пользовательского интерфейса"""
        ui_surface = pygame.Surface((WINDOW_WIDTH, 160), pygame.SRCALPHA)
        ui_surface.fill(COLORS['ui_background'])
        
        self._draw_game_info(ui_surface)
        self._draw_hints(ui_surface)
        self._draw_buttons(ui_surface)
        
        surface.blit(ui_surface, (0, WINDOW_HEIGHT - 160))
    
    def _draw_game_info(self, surface):
        """Отрисовка информации о игре"""
        # Время
        elapsed_time = (pygame.time.get_ticks() - self.start_time) // 1000
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60
        
        time_font = pygame.font.SysFont('consolas', 24)
        time_text = time_font.render(f"ВРЕМЯ: {minutes:02d}:{seconds:02d}", True, COLORS['star_white'])
        surface.blit(time_text, (20, 20))
        
        # Статус игры
        status_text = "СИНХРОНИЗИРОВАНА" if self.completed else "КАЛИБРОВКА"
        status_color = (0, 255, 0) if self.completed else (255, 255, 0)
        status_font = pygame.font.SysFont('consolas', 20)
        status_surface = status_font.render(status_text, True, status_color)
        surface.blit(status_surface, (20, 50))
        
        # Режим игры
        mode_text = "РЕЖИМ: КАРАНДАШ" if self.pencil_mode else "РЕЖИМ: ОСНОВНОЙ"
        mode_color = (150, 150, 255) if self.pencil_mode else (200, 200, 200)
        mode_surface = status_font.render(mode_text, True, mode_color)
        surface.blit(mode_surface, (20, 80))
        
        # Уровень сложности
        difficulty_font = pygame.font.SysFont('consolas', 20)
        difficulty_text = difficulty_font.render(f"УРОВЕНЬ: {self.difficulty}", True, COLORS['star_white'])
        surface.blit(difficulty_text, (20, 110))
    
    def _draw_hints(self, surface):
        """Отрисовка подсказок по управлению"""
        hint_font = pygame.font.SysFont('consolas', 16)
        hints = [
            f"Подсказок: {self.hint_count}",
            "1-9: Ввод чисел",
            "P: Режим карандаша", 
            "DEL: Очистить",
            "H: Подсказка",
            "R: Новая игра",
            "D: Сменить уровень"
        ]
        
        for i, hint in enumerate(hints):
            hint_text = hint_font.render(hint, True, (200, 200, 200))
            surface.blit(hint_text, (WINDOW_WIDTH - 200, 20 + i * 20))
    
    def _draw_buttons(self, surface):
        """Отрисовка кнопок интерфейса"""
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.check_hover(mouse_pos)
            button.draw(surface)

# ==============================================================================
# ОСНОВНАЯ ФУНКЦИЯ ИГРЫ
# ==============================================================================

def main():
    """Главная функция игры"""
    game = CosmicSudoku()
    running = True
    
    while running:
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                _handle_event(event, game)
        
        # Отрисовка игры
        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

def _handle_event(event, game):
    """Обработка игровых событий"""
    if event.type == pygame.MOUSEBUTTONDOWN:
        _handle_mouse_click(event.pos, game)
    
    elif event.type == pygame.KEYDOWN:
        _handle_key_press(event, game)

def _handle_mouse_click(pos, game):
    """Обработка кликов мыши"""
    x, y = pos
    
    # Проверка кликов по кнопкам
    for button in game.buttons:
        if button.check_click((x, y)):
            if button.action:
                button.action()
            return
    
    # Выбор клетки на игровом поле
    if y < GRID_SIZE * CELL_SIZE:
        col = x // CELL_SIZE
        row = y // CELL_SIZE
        if (0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE and
            not game.original[row][col]):
            game.selected = (row, col)

def _handle_key_press(event, game):
    """Обработка нажатий клавиш"""
    # Управление игрой
    if event.key == pygame.K_p:
        game.toggle_pencil()
    elif event.key == pygame.K_h:
        game.use_hint()
    elif event.key == pygame.K_r:
        game.new_game()
    elif event.key == pygame.K_d:
        game.change_difficulty()
    
    # Ввод чисел в выбранную клетку
    if game.selected and not game.completed:
        row, col = game.selected
        
        if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
                        pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]:
            num = int(event.unicode)
            game.place_number(row, col, num)
        
        elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
            if not game.original[row][col]:
                game.grid[row][col] = 0
                game.pencil_marks[row][col].clear()

# ==============================================================================
# ЗАПУСК ПРОГРАММЫ
# ==============================================================================

if __name__ == "__main__":
    main()