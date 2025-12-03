import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import threading
import time

# --- IMPORTAÇÕES DA LÓGICA DE LEGENDAGEM ---
# NECESSÁRIO FAZER TODAS essas instalações antes:
# pip install pygame moviepy==1.0.3 numpy opencv-python SpeechRecognition pydub Pillow
try:
    import cv2
    import moviepy.editor as mp
    import moviepy.config as mp_config
    import speech_recognition as sr
    from pydub import AudioSegment
    import numpy as np

    # Configurando a variável de ambiente (Ajuste o caminho se necessário)
    # Se a versão do ImageMagick for diferente, o nome da pasta será diferente.
    CAMINHO_IMAGEMAGICK = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"

    if os.path.exists(CAMINHO_IMAGEMAGICK):
        mp_config.change_settings({"IMAGEMAGICK_BINARY": CAMINHO_IMAGEMAGICK})
    else:
        # Se não encontrar o arquivo, lança um alerta no console para você saber
        print(f"AVISO CRÍTICO: O arquivo magick.exe não foi encontrado em: {CAMINHO_IMAGEMAGICK}")
    # -----------------------------
    
    LEGEND_READY = True
except ImportError as e:
    messagebox.showerror("Erro de Importação", f"Dependências de legendagem ausentes. Por favor, instale: {e}")
    LEGEND_READY = False
# ---------------------------------------------


class VideoSubtitlerApp:
    def __init__(self, master):
        self.master = master
        master.title("Legendas que educam")
        master.geometry("480x750") 
        master.configure(bg='white')
        
        # Variáveis de estado
        self.video_path = None
        self.current_frame = None
        self.cap = None 
        self.legendas_geradas = None 
        
        # Variável para controlar a animação de carregamento
        self.loading_animation_id = None
        self.loading_step = 0
        
        # --- Configuração da Interface (Mantendo o design do esboço) ---
        self._setup_ui()
        
    def _setup_ui(self):
        # Título
        title_frame = tk.Frame(self.master, height=50)
        title_frame.pack(fill='x', pady=(0, 20)) 
        title_canvas = tk.Canvas(title_frame, bg="#339933", height=50, highlightthickness=0)
        title_canvas.pack(fill='x')
        title_label = tk.Label(
            title_canvas, text="Legendas que educam", bg="#339933", fg="white", 
            font=("Arial", 24, "italic")
        )
        title_canvas.create_window(240, 25, window=title_label)

        # Área de Exibição de Vídeo (O "Quadrado Preto")
        self.video_width = 400
        self.video_height = 250
        self.video_frame = tk.Frame(
            self.master, width=self.video_width, height=self.video_height, 
            bg="#404040", bd=2, relief="sunken"
        )
        self.video_frame.pack(pady=10)
        self.video_frame.pack_propagate(False) 

        # Widget para exibir a prévia do vídeo (Label dentro do Frame)
        self.video_display_label = tk.Label(self.video_frame, bg="#404040")
        self.video_display_label.pack(fill="both", expand=True)

        # Botão "Selecionar arquivo" (Oculto/Exibido dinamicamente)
        self.btn_selecionar = tk.Button(
            self.video_frame, 
            text="Selecionar arquivo", 
            command=self.selecionar_arquivo,
            bg="#32CD32", fg="white", font=("Arial", 12, "bold"),
            width=20, height=2, bd=4, relief="raised", activebackground="#228B22"
        )
        self.btn_selecionar.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Estilo para os botões inferiores
        action_btn_style = {
            "bg": "white", "fg": "#32CD32", "font": ("Arial", 14),
            "width": 20, "bd": 2, "relief": "solid", "activebackground": "#F0FFF0",
            "state": "disabled" 
        }

        # Botão Legendar
        self.btn_legendar = tk.Button(
            self.master, text="Legendar vídeo", command=self.iniciar_legendagem_thread, 
            **action_btn_style
        )
        self.btn_legendar.pack(pady=(40, 15))

        # Botão Salvar
        self.btn_salvar = tk.Button(
            self.master, text="Salvar vídeo", command=self.salvar_video_final,
            **action_btn_style
        )
        self.btn_salvar.pack(pady=10)

        # Botão: Enviar novo arquivo
        new_file_btn_style = action_btn_style.copy()
        new_file_btn_style['state'] = "normal" 
        new_file_btn_style['fg'] = "gray" 
        
        self.btn_novo_arquivo = tk.Button(
            self.master, text="Enviar novo arquivo", command=self._reset_ui,
            **new_file_btn_style
        )
        
    # --- Lógica de Interface e Ações ---

    # --- Animação de Carregamento ---
    def _start_loading_animation(self, base_text):
        self.loading_step = 0
        self.loading_text = base_text
        self.video_display_label.config(image='', fg="red") # Remove o frame do vídeo
        self._animate_loading()

    def _animate_loading(self):
        dots = "." * (self.loading_step % 4)
        self.video_display_label.config(text=f"{self.loading_text}{dots}")
        self.loading_step += 1
        # Agenda a próxima atualização (a cada 300ms)
        self.loading_animation_id = self.master.after(300, self._animate_loading)

    def _stop_loading_animation(self):
        if self.loading_animation_id:
            self.master.after_cancel(self.loading_animation_id)
            self.loading_animation_id = None
        self.video_display_label.config(text="")
    # ---------------------------------------

    def selecionar_arquivo(self):
        if self.cap:
            self.cap.release() 
            self.cap = None
        
        self.video_path = filedialog.askopenfilename(
            title="Selecione um arquivo de vídeo",
            filetypes=(("Arquivos de Vídeo", "*.mp4;*.avi;*.mov"),
                       ("Todos os arquivos", "*.*"))
        )
        if self.video_path:
            self.video_display_label.config(text="Carregando vídeo...", fg="white")
            self.btn_selecionar.place_forget() 
            self.btn_novo_arquivo.pack(pady=20) 
            
            self.cap = cv2.VideoCapture(self.video_path)
            
            if not self.cap.isOpened():
                messagebox.showerror("Erro de Vídeo", "Não foi possível carregar o vídeo.")
                self._reset_ui()
                return

            self.btn_legendar.config(state="normal")
            self.btn_salvar.config(state="disabled")
            self.update_frame() # Inicia a prévia do vídeo
        else:
            self._reset_ui()

    def update_frame(self):
        if self.cap and self.cap.isOpened() and self.loading_animation_id is None:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.resize(frame, (self.video_width, self.video_height))
                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(image)
                self.current_frame = ImageTk.PhotoImage(image=image)
                self.video_display_label.config(image=self.current_frame)
                self.video_display_label.image = self.current_frame
                
                self.master.after(33, self.update_frame) 
            else:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                self.master.after(33, self.update_frame)
        elif self.loading_animation_id is not None:
             # Se a animação estiver rodando, não atualiza o frame do vídeo, apenas a animação
             pass
        else:
            self.video_display_label.config(image='', text="Área de exibição do vídeo", fg="gray")


    def _reset_ui(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        self._stop_loading_animation() # Garante que a animação pare
        self.video_path = None
        self.legendas_geradas = None
        
        self.btn_novo_arquivo.pack_forget() 
        
        self.btn_selecionar.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.video_display_label.config(image='', text="")
        self.btn_legendar.config(state="disabled")
        self.btn_salvar.config(state="disabled")

    # --- Integração com a Lógica de Legenda ---
    
    def iniciar_legendagem_thread(self):
        if not LEGEND_READY or not self.video_path: return
        self.btn_legendar.config(state="disabled")
        self.btn_salvar.config(state="disabled")
        
        # --- Inicia a animação de carregamento ---
        self._start_loading_animation("Processando legendas")
        
        threading.Thread(target=self._processar_legendas).start()

    def _processar_legendas(self):
        try:
            audio_path = self.extrair_audio(self.video_path)
            if not audio_path:
                raise Exception("Falha na extração do áudio.")
            
            # Atualiza o texto da animação (opcional)
            self.master.after(0, lambda: self._start_loading_animation("Transcrevendo áudio"))

            self.legendas_geradas = self.transcrever_audio(audio_path)

            if not self.legendas_geradas or all(not l["texto"].strip() for l in self.legendas_geradas):
                messagebox.showwarning("Aviso", "Não foi possível gerar legendas significativas.")
                self.master.after(0, lambda: self._restore_after_legend(False)) 
                return

            self.master.after(0, lambda: self._restore_after_legend(True)) 

        except Exception as e:
            messagebox.showerror("Erro de Legenda", f"Ocorreu um erro no processamento: {e}")
            self.master.after(0, lambda: self._restore_after_legend(False))

        finally:
            if 'audio_path' in locals() and audio_path and os.path.exists(audio_path):
                 os.remove(audio_path)

    def _restore_after_legend(self, success):
        self._stop_loading_animation() # Para a animação
        self.btn_legendar.config(state="normal")
        
        if success:
            messagebox.showinfo("Sucesso", "Legendas geradas com sucesso! Clique em 'Salvar vídeo' para renderizar.")
            self.btn_salvar.config(state="normal")
            # Volta a exibir o frame do vídeo após o processamento
            self.update_frame()
        else:
            self.btn_salvar.config(state="disabled")
            self.video_display_label.config(text="FALHA NO PROCESSAMENTO", fg="red")


    def salvar_video_final(self):
        if not self.video_path or not self.legendas_geradas:
            messagebox.showwarning("Aviso", "Gere as legendas antes de salvar.")
            return

        caminho_salvar = filedialog.asksaveasfilename(
            title="Salvar vídeo legendado como",
            defaultextension=".mp4",
            filetypes=(("Arquivos de Vídeo MP4", "*.mp4"),)
        )
        
        if caminho_salvar:
            self.btn_legendar.config(state="disabled")
            self.btn_salvar.config(state="disabled")
            
            # --- Animação durante a renderização ---
            self._start_loading_animation("Renderizando vídeo final")
            
            threading.Thread(target=self._renderizar_video, args=(caminho_salvar,)).start()
        
    def _renderizar_video(self, caminho_salvar):
        erro_ocorrido = None 
        
        try:
            self.reproduzir_video_com_legenda(self.video_path, self.legendas_geradas, caminho_salvar)
        except Exception as e:
            erro_ocorrido = str(e)
        finally:
            self.master.after(0, self._stop_loading_animation) # Para a animação
            
            if erro_ocorrido:
                self.master.after(0, lambda: messagebox.showerror("Erro de Renderização", f"Ocorreu um erro ao salvar o vídeo final: {erro_ocorrido}"))
                self.master.after(0, lambda: self.video_display_label.config(text="FALHA NA RENDERIZAÇÃO", fg="red"))
            else:
                self.master.after(0, lambda: messagebox.showinfo("Renderização Concluída", f"Vídeo salvo em: {caminho_salvar}"))
                self.master.after(0, lambda: self.video_display_label.config(text="PRONTO", fg="green"))

            self.master.after(0, lambda: self.btn_legendar.config(state="normal"))
            self.master.after(0, lambda: self.btn_salvar.config(state="normal"))
            # Volta a exibir o frame do vídeo
            self.master.after(0, self.update_frame)


    # --- Métodos de Legenda ---
    
    def extrair_audio(self, video_path, audio_path="temp_audio.wav"):
        if not os.path.exists(video_path): return None
        try:
            video = mp.VideoFileClip(video_path)
            video.audio.write_audiofile(audio_path, logger=None)
            return audio_path
        except Exception as e:
            print(f"Ocorreu um erro ao extrair o áudio: {e}")
            return None

    def transcrever_audio(self, audio_path, chunk_duration_ms=5000):
        if not os.path.exists(audio_path): return []
        try:
            audio = AudioSegment.from_wav(audio_path)
            recognizer = sr.Recognizer()
            transcricoes = []
            chunk_path = "temp_chunk.wav"
            
            for i in range(0, len(audio), chunk_duration_ms):
                chunk = audio[i:i + chunk_duration_ms]
                chunk.export(chunk_path, format="wav")

                with sr.AudioFile(chunk_path) as source:
                    audio_data = recognizer.record(source)
                    try:
                        texto = recognizer.recognize_google(audio_data, language='pt-BR')
                    except sr.UnknownValueError:
                        texto = ""
                    except sr.RequestError as e:
                        print(f"Erro na API de reconhecimento de fala; {e}")
                        texto = ""
                transcricoes.append({"texto": texto, "duracao": len(chunk) / 1000.0})
            
            if os.path.exists(chunk_path):
                os.remove(chunk_path)
            return transcricoes
        except Exception as e:
            print(f"Ocorreu um erro ao transcrever o áudio: {e}")
            return []
        
    def reproduzir_video_com_legenda(self, video_path, legendas, output_path):
        if not os.path.exists(video_path): raise FileNotFoundError(f"Vídeo não encontrado: {video_path}")

        video = mp.VideoFileClip(video_path)
        clips_legendados = []
        tempo_acumulado = 0.0
        
        for legenda_info in legendas:
            texto_legenda = legenda_info["texto"]
            duracao_legenda = legenda_info["duracao"]
            
            if texto_legenda.strip():
                txt_clip = mp.TextClip(txt=texto_legenda, font="Arial-Bold", fontsize=40, color='yellow',
                                        method='caption', size=(video.w - 40, None), bg_color='transparent',
                                        stroke_color='black', stroke_width=2) 
                
                txt_clip = txt_clip.set_position(('center', 'bottom')).set_duration(duracao_legenda)
                txt_clip = txt_clip.set_start(tempo_acumulado)
                clips_legendados.append(txt_clip)
                
            tempo_acumulado += duracao_legenda

        video_legendado = mp.CompositeVideoClip([video] + clips_legendados)
        video_legendado.audio = video.audio
        
        print("\nRenderizando o vídeo final...")
        
        video_legendado.write_videofile(output_path,
                                        codec="libx264",
                                        audio_codec="aac",
                                        threads=4, 
                                        logger='bar')
        print(f"\nVídeo final salvo em: {output_path}")

# --- Execução da Aplicação ---
if __name__ == "__main__":
    root = tk.Tk()
    app = VideoSubtitlerApp(root)
    root.mainloop()