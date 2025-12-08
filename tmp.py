import matplotlib.pyplot as plt
from matplotlib.patches import Circle

def draw_venn_hatched():
    # --- 1. Дані та налаштування полотна ---
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect('equal')
    ax.axis('off')

    # Координати центрів та радіус
    cA, rA = (5, 6.5), 2.5
    cB, rB = (3.5, 4), 2.5
    cC, rC = (6.5, 4), 2.5

    # --- 2. Малюємо БАЗОВІ кольорові кола (без штрихування) ---
    # Використовуємо alpha=0.4 для приємного змішування кольорів
    base_A = Circle(cA, rA, color='skyblue', alpha=0.4)
    base_B = Circle(cB, rB, color='lightgreen', alpha=0.4)
    base_C = Circle(cC, rC, color='lightpink', alpha=0.4)

    ax.add_patch(base_A)
    ax.add_patch(base_B)
    ax.add_patch(base_C)

    # --- 3. Малюємо ШТРИХУВАННЯ в перетинах (Техніка Clipping) ---
    # Налаштування штрихування
    hatch_style = '///'     # Тип штриха (можна спробувати 'xxx', '|||', '\\\\\\')
    hatch_color = 'black'   # Колір ліній штриха
    hatch_alpha = 0.2       # Прозорість ліній штриха

    # --- Перетин A і B ---
    hatch_patch_AB = Circle(cA, rA, facecolor='none', edgecolor=hatch_color, 
                            hatch=hatch_style, alpha=hatch_alpha, lw=0)
    
    clip_path_B = Circle(cB, rB, transform=ax.transData)
    
    hatch_patch_AB.set_clip_path(clip_path_B)
    ax.add_patch(hatch_patch_AB)

    # --- Перетин A і C ---
    hatch_patch_AC = Circle(cA, rA, facecolor='none', edgecolor=hatch_color, 
                            hatch=hatch_style, alpha=hatch_alpha, lw=0)
    clip_path_C = Circle(cC, rC, transform=ax.transData)
    hatch_patch_AC.set_clip_path(clip_path_C)
    ax.add_patch(hatch_patch_AC)

    hatch_patch_BC = Circle(cB, rB, facecolor='none', edgecolor=hatch_color, 
                            hatch=hatch_style, alpha=hatch_alpha, lw=0)
    # Використовуємо clip_path_C, створений вище
    hatch_patch_BC.set_clip_path(clip_path_C)
    ax.add_patch(hatch_patch_BC)
    
    # Примітка: Центральний перетин (A і B і C) автоматично отримає подвійне 
    # штрихування, оскільки на нього накладуться шари AB і AC.

    # --- 4. Додаємо контури та текст (як і раніше) ---
    for c_data, color in [(base_A, 'blue'), (base_B, 'green'), (base_C, 'crimson')]:
        outline = Circle(c_data.center, c_data.radius, edgecolor=color, facecolor='none', lw=2)
        ax.add_patch(outline)

    # Підписи множин
    ax.text(5, 9.2, "A", fontsize=24, color='blue', fontweight='bold', ha='center')
    ax.text(0.8, 3.5, "B", fontsize=24, color='green', fontweight='bold', ha='center')
    ax.text(9.2, 3.5, "C", fontsize=24, color='crimson', fontweight='bold', ha='center')

    # Розміщення елементів
    ax.text(5, 7.5, "a", fontsize=18, fontweight='bold')      # Тільки A
    ax.text(3.8, 5.5, "b, c", fontsize=18, fontweight='bold') # A перетин B
    ax.text(6.2, 5.5, "d", fontsize=18, fontweight='bold')    # A перетин C
    ax.text(7.5, 4, "e", fontsize=18, fontweight='bold')      # Тільки C
    ax.text(1, 9, "f", fontsize=18, style='italic')           # Universe
    ax.text(9, 9, "g", fontsize=18, style='italic')           # Universe

    plt.title("Візуалізація зі штрихованими перетинами", fontsize=16)
    plt.show()

if __name__ == "__main__":
    draw_venn_hatched()