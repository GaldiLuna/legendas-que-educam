import tkinter as tk
from tkinter import filedialog, ttk

# --- Funções de Ação (Ainda sem implementação completa de vídeo/legenda) ---

def selecionar_arquivo():
    # Abre uma caixa de diálogo para selecionar o arquivo de vídeo
    caminho_video = filedialog.askopenfilename(
        title="Selecione um arquivo de vídeo",
        filetypes=(("Arquivos de Vídeo", "*.mp4;*.avi;*.mov"),
                   ("Todos os arquivos", "*.*"))
    )
    if caminho_video:
        print(f"Vídeo selecionado: {caminho_video}")
        # **Aqui você adicionaria a lógica para carregar e começar a exibir o vídeo**
        # Ex: carregar o primeiro frame usando OpenCV e exibir no widget `video_frame`
    else:
        print("Nenhum arquivo selecionado.")

def legendar_video():
    print("Iniciando processo de legendagem...")
    # **Aqui viria a lógica para adicionar ou editar legendas no vídeo**
    # Ex: Abrir uma nova janela ou área de texto para edição das legendas, 
    # sincronizar com o tempo de reprodução, etc.

def salvar_video():
    print("Salvando vídeo legendado...")
    # **Aqui viria a lógica para processar o vídeo com as novas legendas e salvá-lo**
    # Ex: Usar uma biblioteca de processamento de vídeo (como MoviePy ou FFmpeg/OpenCV)
    # para "queimar" (embedar) a legenda no vídeo e salvar um novo arquivo.
    caminho_salvar = filedialog.asksaveasfilename(
        title="Salvar vídeo legendado como",
        defaultextension=".mp4",
        filetypes=(("Arquivos de Vídeo MP4", "*.mp4"),)
    )
    if caminho_salvar:
        print(f"Salvando em: {caminho_salvar}")
    else:
        print("Operação de salvar cancelada.")

# --- Configuração da Janela Principal ---

# 1. Cria a janela principal
root = tk.Tk()
root.title("Legendas que Educam")
root.geometry("480x700") # Tamanho inicial (ajustável)
root.configure(bg='white') # Fundo branco para combinar com o esboço

# --- Título (Legendas que educam) ---

# Cria um Frame para a barra de título e simula o gradiente de cor do esboço
title_frame = tk.Frame(root, height=50)
title_frame.pack(fill='x', pady=(0, 20)) 

# O Tkinter não suporta gradientes diretamente, então vamos usar uma cor sólida ou uma imagem.
# Aqui, usamos cores que se aproximam do verde do esboço.
# Para o gradiente real, você precisaria de uma imagem ou de um Canvas mais complexo.
# Usamos um Canvas para desenhar o fundo verde superior (simplesmente verde)
title_canvas = tk.Canvas(title_frame, bg="#339933", height=50, highlightthickness=0)
title_canvas.pack(fill='x')

# Adiciona o texto do título
title_label = tk.Label(
    title_canvas, 
    text="Legendas que Educam", 
    bg="#339933", # Cor de fundo igual ao Canvas
    fg="white", 
    font=("Arial", 24, "italic") # Fonte para combinar com a estética
)
# Posiciona o label no centro do Canvas
title_canvas.create_window(240, 25, window=title_label)


# --- Área de Exibição de Vídeo (O "Quadrado Preto") ---

# Cria um Frame para simular a área do vídeo
# Dimensões aproximadas do esboço: 400 pixels de largura e 250 de altura
video_width = 400
video_height = 250

video_frame = tk.Frame(root, 
                       width=video_width, 
                       height=video_height, 
                       bg="#404040", # Cor cinza escuro para simular a cor do esboço
                       bd=2, # Borda (opcional)
                       relief="sunken") # Efeito de afundado (opcional)
video_frame.pack(pady=10)
# Garante que o Frame não mude de tamanho com o conteúdo interno
video_frame.pack_propagate(False) 

# --- Botão "Selecionar arquivo" (Dentro da Área de Vídeo) ---

# Estilo e cor para o botão de destaque
select_btn_style = {
    "bg": "#32CD32", # Verde limão/brilhante
    "fg": "white",
    "font": ("Arial", 12, "bold"),
    "width": 20, 
    "height": 2, 
    "bd": 4, # Borda mais grossa
    "relief": "raised", # Efeito 3D de relevo
    "activebackground": "#228B22" # Cor ao clicar
}

btn_selecionar = tk.Button(
    video_frame, 
    text="Selecionar arquivo", 
    command=selecionar_arquivo,
    **select_btn_style # Aplica o dicionário de estilo
)
# Posiciona o botão no centro do Frame de vídeo
btn_selecionar.place(relx=0.5, rely=0.5, anchor=tk.CENTER)


# --- Botões de Ação (Legendar e Salvar) ---

# Estilo e cor para os botões inferiores (contorno verde)
action_btn_style = {
    "bg": "white", # Fundo branco
    "fg": "#32CD32", # Texto verde
    "font": ("Arial", 14),
    "width": 20,
    "bd": 2, # Espessura da borda
    "relief": "solid", # Borda sólida
    "activebackground": "#F0FFF0" # Cor ao clicar (verde bem claro)
}

# Botão "Legendar vídeo"
btn_legendar = tk.Button(
    root, 
    text="Legendar vídeo", 
    command=legendar_video,
    **action_btn_style
)
btn_legendar.pack(pady=(40, 15)) # Espaçamento para afastar do vídeo

# Botão "Salvar vídeo"
btn_salvar = tk.Button(
    root, 
    text="Salvar vídeo", 
    command=salvar_video,
    **action_btn_style
)
btn_salvar.pack(pady=10)


# Inicia o loop principal do Tkinter para exibir a janela
root.mainloop()