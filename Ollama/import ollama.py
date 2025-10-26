import ollama

import ollama

# Более легкие и быстрые модели
fast_models = [
    'qwen2.5:0.5b',      # Очень быстрая, но менее точная
    'llama3.2:1b',       # Быстрая и достаточно умная
    'phi3:mini',         # Оптимизирована для скорости
    'gemma2:2b',         # Хороший баланс скорость/качество
]

try:
    response = ollama.chat(model='qwen2.5:0.5b', messages=[
    {'role': 'user', 'content': 'Объясни теорему Пифагора для 8 класса'}
])

    
    # Выводим ответ один раз
    print(response['message']['content'])
    
except Exception as e:
    print(f"Произошла ошибка: {e}")