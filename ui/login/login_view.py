"""Vista de Login Profesional - Diseño de Dos Columnas Mejorado"""

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import webbrowser
from PIL import Image, ImageTk, ImageFilter
from app.base_view import BaseView
from ui.components.button import CustomButton
from core.auth import AuthService
from core.logger import logger
from config.email_config import EmailConfig


class LoginView(BaseView):
    """Vista de inicio de sesión profesional con panel lateral de imagen"""

    def _setup_view(self):
        """Configurar la interfaz de usuario del login"""
        # Paleta de colores profesional moderna
        self.colors = {
            'primary': '#1E88E5',
            'primary_dark': '#1565C0',
            'primary_light': '#42A5F5',
            'accent': '#FF6F00',
            'accent_light': '#FFA726',
            'success': '#2E7D32',
            'danger': '#D32F2F',
            'warning': '#FFA726',
            'white': '#FFFFFF',
            'light_gray': '#F8F9FA',
            'medium_gray': '#E0E0E0',
            'dark_gray': '#424242',
            'text': '#212121',
            'text_secondary': '#757575',
            'border': '#E0E0E0',
            'shadow': '#CCCCCC',
            # Colores para el panel izquierdo con estética translúcida
            'panel_bg': '#10182b',
            'panel_overlay': '#10182bcc',
            'panel_text': '#F8FAFC',
            'panel_text_light': '#d7dff2',
            'panel_accent': '#f4c152',
            'panel_chip': '#10182b',
            'panel_glass': '#1b2336',
        }

        # Configuración de seguridad
        self._failed_attempts = 0
        self._max_attempts = 4
        self._lockout_seconds = 30
        self._lockout_remaining = 0
        self._password_visible = False
        self._is_loading = False

        # Detectar tamaño de pantalla y establecer modo responsivo
        self._detect_screen_size()
        
        # Crear la interfaz de dos columnas
        self._create_two_column_ui()
        
        # Vincular eventos de teclado y redimensionamiento
        self.bind('<Return>', lambda e: self._handle_login())
        self.bind('<Configure>', self._on_window_resize)

    def _detect_screen_size(self):
        """Detectar tamaño de pantalla y establecer configuración responsiva"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Definir breakpoints responsivos
        if screen_width >= 1920:  # 4K o pantallas grandes
            self.screen_mode = 'xlarge'
            self.scale_factor = 1.3
            self.left_weight = 7
            self.right_weight = 3
            self.logo_size = 160
            self.card_width = 450
            self.card_height = 700
            self.font_scale = 1.2
        elif screen_width >= 1600:  # Pantallas grandes
            self.screen_mode = 'large'
            self.scale_factor = 1.15
            self.left_weight = 7
            self.right_weight = 3
            self.logo_size = 145
            self.card_width = 420
            self.card_height = 670
            self.font_scale = 1.1
        elif screen_width >= 1366:  # Pantallas normales
            self.screen_mode = 'medium'
            self.scale_factor = 1.0
            self.left_weight = 7
            self.right_weight = 3
            self.logo_size = 130
            self.card_width = 390
            self.card_height = 640
            self.font_scale = 1.0
        elif screen_width >= 1024:  # Tablets landscape
            self.screen_mode = 'small'
            self.scale_factor = 0.85
            self.left_weight = 6
            self.right_weight = 4
            self.logo_size = 110
            self.card_width = 350
            self.card_height = 580
            self.font_scale = 0.9
        else:  # Tablets portrait / móviles
            self.screen_mode = 'xsmall'
            self.scale_factor = 0.7
            self.left_weight = 0  # Ocultar panel izquierdo
            self.right_weight = 10
            self.logo_size = 90
            self.card_width = 320
            self.card_height = 520
            self.font_scale = 0.8
        
        # Almacenar dimensiones de pantalla
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        logger.debug(f'Pantalla detectada: {screen_width}x{screen_height}, modo: {self.screen_mode}')
    
    def _on_window_resize(self, event=None):
        """Manejar redimensionamiento de ventana"""
        if event and event.widget == self:
            # Solo procesar si cambió significativamente
            new_width = self.winfo_width()
            new_height = self.winfo_height()
            
            # Detectar si necesitamos cambiar de modo
            if hasattr(self, '_last_width'):
                width_change = abs(new_width - self._last_width)
                if width_change > 100:  # Cambio significativo
                    self._detect_screen_size()
                    # Nota: En producción, aquí se podría recrear la UI
            
            self._last_width = new_width
            self._last_height = new_height

    def _open_whatsapp(self):
        """Abrir WhatsApp para soporte directo"""
        try:
            # Número de WhatsApp con código de país (sin +, espacios ni guiones)
            phone_number = "51916275289"
            
            # Mensaje predefinido (opcional)
            message = "Hola, necesito soporte con el Sistema Doña Rosa"
            
            # Codificar el mensaje para URL
            import urllib.parse
            encoded_message = urllib.parse.quote(message)
            
            # Crear URL de WhatsApp
            whatsapp_url = f"https://wa.me/{phone_number}?text={encoded_message}"
            
            # Abrir en el navegador predeterminado
            webbrowser.open(whatsapp_url)
            
            logger.info(f"WhatsApp abierto para soporte: {phone_number}")
            
        except Exception as e:
            logger.error(f"Error al abrir WhatsApp: {str(e)}")
            messagebox.showerror(
                "Error",
                "No se pudo abrir WhatsApp. Por favor, contacte directamente al +51 916275289"
            )

    def _send_email(self, sender_name, sender_email, subject, message):
        """Enviar mensaje de soporte vía SMTP; guardar localmente si no hay credenciales"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        support_body = (
            f"Nueva solicitud de soporte\n"
            f"Fecha: {timestamp}\n"
            f"Nombre: {sender_name}\n"
            f"Email: {sender_email}\n"
            f"Asunto: {subject}\n"
            f"{'-' * 60}\n\n"
            f"Mensaje:\n{message.strip()}\n"
        )

        def save_local_copy():
            log_dir = os.path.join('data', 'logs')
            os.makedirs(log_dir, exist_ok=True)
            file_name = f"soporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            file_path = os.path.join(log_dir, file_name)
            with open(file_path, 'w', encoding='utf-8') as handler:
                handler.write(support_body)
            logger.info(f"Solicitud de soporte guardada localmente en {file_path}")
            return file_path

        smtp_password = EmailConfig.get_smtp_password()

        if smtp_password:
            try:
                msg = MIMEMultipart()
                msg['From'] = f"{EmailConfig.SENDER_NAME} <{EmailConfig.SENDER_EMAIL}>"
                msg['To'] = EmailConfig.RECIPIENT_EMAIL
                msg['Subject'] = f"[Soporte Doña Rosa] {subject}"
                msg.attach(MIMEText(support_body, 'plain', 'utf-8'))

                server = smtplib.SMTP(EmailConfig.SMTP_SERVER, EmailConfig.SMTP_PORT)
                server.starttls()
                server.login(EmailConfig.SENDER_EMAIL, smtp_password)
                server.sendmail(EmailConfig.SENDER_EMAIL, EmailConfig.RECIPIENT_EMAIL, msg.as_string())
                server.quit()

                logger.info('Correo de soporte enviado correctamente')
                return True, None
            except Exception as smtp_error:
                logger.error(f'Error enviando correo de soporte: {smtp_error}')
                try:
                    return True, save_local_copy()
                except Exception as local_error:
                    logger.error(f'No se pudo guardar respaldo local: {local_error}')
                    return False, str(local_error)
        else:
            logger.warning('Credenciales SMTP no configuradas; guardando solicitud localmente')
            try:
                return True, save_local_copy()
            except Exception as local_error:
                logger.error(f'No se pudo guardar respaldo local: {local_error}')
                return False, str(local_error)

    def _create_two_column_ui(self):
        """Crear interfaz de dos columnas responsiva (imagen izquierda, formulario derecha)"""
        # Contenedor principal con grid
        self.main_container = tk.Frame(self, bg=self.colors['white'])
        self.main_container.pack(fill='both', expand=True)
        
        # Configurar grid de forma responsiva
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # En pantallas pequeñas, ocultar el panel izquierdo
        if self.left_weight > 0:
            min_left = int(600 * self.scale_factor)
            min_right = int(380 * self.scale_factor)
            self.main_container.grid_columnconfigure(0, weight=self.left_weight, minsize=min_left)
            self.main_container.grid_columnconfigure(1, weight=self.right_weight, minsize=min_right)
            
            # Panel izquierdo (Imagen/Branding)
            self.left_panel = self._create_left_panel()
            self.left_panel.grid(row=0, column=0, sticky='nsew')
        else:
            # Solo panel derecho para pantallas pequeñas
            self.main_container.grid_columnconfigure(0, weight=1)
        
        # Panel derecho (Formulario)
        column_index = 1 if self.left_weight > 0 else 0
        self.right_panel = self._create_right_panel()
        self.right_panel.grid(row=0, column=column_index, sticky='nsew')

    def _create_left_panel(self):
        """Crear panel izquierdo con estética minimal "glass"""  # pylint: disable=too-many-locals
        panel = tk.Frame(self.main_container, bg=self.colors['panel_bg'])
        self._load_enhanced_background(panel)

        glass = tk.Frame(
            panel,
            bg=self.colors['panel_glass'],
            padx=int(32 * self.scale_factor),
            pady=int(36 * self.scale_factor)
        )
        glass.place(relx=0.5, rely=0.5, anchor='center')

        # Logo + copy
        logo_canvas = tk.Canvas(
            glass,
            width=self.logo_size,
            height=self.logo_size,
            bg=self.colors['panel_glass'],
            highlightthickness=0
        )
        logo_canvas.pack(pady=(0, int(24 * self.scale_factor)))
        logo_canvas.create_oval(4, 4, self.logo_size - 4, self.logo_size - 4,
                                outline=self.colors['panel_accent'], width=2)
        logo_canvas.create_oval(10, 10, self.logo_size - 10, self.logo_size - 10,
                                fill=self.colors['panel_chip'], outline='')
        logo_canvas.create_text(self.logo_size / 2, self.logo_size / 2,
                                text='🏪', font=tkfont.Font(size=int(58 * self.scale_factor)))

        tk.Label(
            glass,
            text='Bodega Doña Rosa',
            font=tkfont.Font(family='Segoe UI', size=int(36 * self.font_scale), weight='bold'),
            bg=self.colors['panel_glass'],
            fg=self.colors['panel_text']
        ).pack(pady=(int(6 * self.scale_factor), int(6 * self.scale_factor)))

        tk.Label(
            glass,
            text='Sistema Integral de Gestión Comercial',
            font=tkfont.Font(family='Segoe UI', size=int(16 * self.font_scale)),
            bg=self.colors['panel_glass'],
            fg=self.colors['panel_text_light']
        ).pack(pady=(0, int(20 * self.scale_factor)))

        return panel

    def _load_enhanced_background(self, panel):
        """Cargar imagen de fondo mejorada con efectos"""
        try:
            img_paths = [
                os.path.join('assets', 'images', 'login_bg.jpg'),
                os.path.join('assets', 'images', 'login_bg.png'),
                os.path.join('assets', 'images', 'background.jpg')
            ]
            
            for img_path in img_paths:
                if os.path.exists(img_path):
                    def set_bg(event=None):
                        try:
                            w = max(400, panel.winfo_width())
                            h = max(400, panel.winfo_height())
                            
                            # Cargar y redimensionar imagen
                            img = Image.open(img_path).resize((w, h), Image.LANCZOS)
                            
                            # Aplicar desenfoque sutil para efecto profesional
                            img = img.filter(ImageFilter.GaussianBlur(radius=1))
                            
                            # Overlay más ligero para mostrar la imagen con claridad
                            overlay = Image.new('RGBA', img.size, (32, 45, 78, 90))
                            img = img.convert('RGBA')
                            img = Image.alpha_composite(img, overlay)
                            
                            photo = ImageTk.PhotoImage(img)
                            
                            if not hasattr(panel, '_bg_label'):
                                panel._bg_label = tk.Label(panel, image=photo, bd=0)
                                panel._bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                                panel._bg_label.lower()
                            else:
                                panel._bg_label.config(image=photo)
                            
                            panel._bg_label.image = photo
                        except Exception as e:
                            logger.debug(f"Error configurando fondo: {e}")
                    
                    panel.bind('<Configure>', set_bg)
                    panel.after(50, set_bg)
                    break
        except Exception as e:
            logger.debug(f"No se pudo cargar imagen de fondo: {e}")

    def _create_right_panel(self):
        """Crear panel derecho mejorado con formulario de login responsivo"""
        panel = tk.Frame(self.main_container, bg=self.colors['light_gray'])
        
        # Card centrada con tamaño responsivo
        card = tk.Frame(
            panel,
            bg=self.colors['white'],
            relief='flat',
            borderwidth=0
        )
        card.place(relx=0.5, rely=0.5, anchor='center', width=self.card_width, height=self.card_height)
        
        # Canvas con scrollbar para el contenido
        canvas = tk.Canvas(card, bg=self.colors['white'], highlightthickness=0)
        scrollbar = tk.Scrollbar(card, orient='vertical', command=canvas.yview)
        
        # Frame contenedor scrolleable
        scrollable_frame = tk.Frame(canvas, bg=self.colors['white'])
        scrollable_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar canvas
        canvas.pack(side='left', fill='both', expand=True)
        # Scrollbar solo se muestra si es necesario
        
        # Contenido del card con padding responsivo
        content = tk.Frame(scrollable_frame, bg=self.colors['white'])
        content.pack(fill='both', expand=True, padx=int(35 * self.scale_factor), pady=int(25 * self.scale_factor))
        
        # Habilitar scroll con rueda del mouse
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Avatar circular mejorado (responsivo)
        avatar_size = int(75 * self.scale_factor)
        avatar_canvas = tk.Canvas(
            content,
            width=avatar_size,
            height=avatar_size,
            bg=self.colors['white'],
            highlightthickness=0
        )
        avatar_canvas.pack(pady=(0, 14))
        
        # Anillo exterior decorativo
        avatar_canvas.create_oval(
            2, 2, avatar_size-2, avatar_size-2,
            fill='',
            outline=self.colors['primary_light'],
            width=3
        )
        # Círculo principal
        avatar_canvas.create_oval(
            10, 10, avatar_size-10, avatar_size-10,
            fill=self.colors['primary'],
            outline=self.colors['primary_dark'],
            width=3
        )
        # Icono de usuario (responsivo)
        avatar_canvas.create_text(
            avatar_size/2, avatar_size/2,
            text='👤',
            font=tkfont.Font(size=int(45 * self.font_scale))
        )
        
        # Título del formulario (responsivo)
        title = tk.Label(
            content,
            text='Iniciar Sesión',
            font=tkfont.Font(family='Segoe UI', size=int(23 * self.font_scale), weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        title.pack(pady=(0, int(6 * self.scale_factor)))
        
        # Subtítulo (responsivo)
        subtitle = tk.Label(
            content,
            text='Ingrese sus credenciales para acceder',
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale)),
            bg=self.colors['white'],
            fg=self.colors['text_secondary']
        )
        subtitle.pack(pady=(0, int(16 * self.scale_factor)))
        
        # Campos de entrada mejorados (responsivos)
        self.username_container = self._create_enhanced_input(
            content,
            label='Usuario',
            icon='👤',
            placeholder='Ingrese su nombre de usuario',
            is_password=False
        )
        self.username_container.pack(fill='x', pady=(0, int(18 * self.scale_factor)))
        
        self.password_container = self._create_enhanced_input(
            content,
            label='Contraseña',
            icon='🔒',
            placeholder='Ingrese su contraseña',
            is_password=True
        )
        self.password_container.pack(fill='x', pady=(0, int(12 * self.scale_factor)))
        
        # Selector de tipo de usuario
        self._create_role_selector(content)
        
        # Opciones: Recordar / Olvidó contraseña (responsivo)
        options_frame = tk.Frame(content, bg=self.colors['white'])
        options_frame.pack(fill='x', pady=(0, int(14 * self.scale_factor)))
        
        self.remember_var = tk.BooleanVar(value=False)
        remember_check = tk.Checkbutton(
            options_frame,
            text='Recordarme',
            variable=self.remember_var,
            bg=self.colors['white'],
            font=tkfont.Font(family='Segoe UI', size=10),
            cursor='hand2',
            activebackground=self.colors['white'],
            selectcolor=self.colors['white'],
            fg=self.colors['text']
        )
        remember_check.pack(side='left')
        
        forgot_label = tk.Label(
            options_frame,
            text='¿Olvidó su contraseña?',
            font=tkfont.Font(family='Segoe UI', size=10),
            bg=self.colors['white'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        forgot_label.pack(side='right')
        forgot_label.bind('<Button-1>', self._show_forgot_password)
        forgot_label.bind('<Enter>', lambda e: forgot_label.config(
            font=tkfont.Font(family='Segoe UI', size=10, underline=True)
        ))
        forgot_label.bind('<Leave>', lambda e: forgot_label.config(
            font=tkfont.Font(family='Segoe UI', size=10)
        ))
        
        # Mensaje de estado
        self.status_label = tk.Label(
            content,
            text='',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['white'],
            wraplength=320
        )
        self.status_label.pack(pady=(0, 8))
        
        # Botón de inicio de sesión con diseño moderno y atractivo
        btn_container = tk.Frame(content, bg=self.colors['white'])
        btn_container.pack(fill='x', pady=(0, 14))
        
        self.login_button = tk.Button(
            btn_container,
            text='🔐  Iniciar Sesión',
            font=tkfont.Font(family='Segoe UI', size=12, weight='bold'),
            bg=self.colors['primary'],
            fg=self.colors['white'],
            activebackground=self.colors['primary_dark'],
            activeforeground=self.colors['white'],
            relief='flat',
            cursor='hand2',
            command=self._handle_login,
            borderwidth=0,
            padx=20,
            pady=12
        )
        self.login_button.pack(fill='x')
        
        # Efectos hover mejorados para el botón
        def on_enter(e):
            if not self._is_loading:
                self.login_button.config(
                    bg=self.colors['primary_dark'],
                    font=tkfont.Font(family='Segoe UI', size=12, weight='bold')
                )
        
        def on_leave(e):
            if not self._is_loading:
                self.login_button.config(
                    bg=self.colors['primary'],
                    font=tkfont.Font(family='Segoe UI', size=12, weight='bold')
                )
        
        self.login_button.bind('<Enter>', on_enter)
        self.login_button.bind('<Leave>', on_leave)
        
        # Separador elegante
        separator_frame = tk.Frame(content, bg=self.colors['white'])
        separator_frame.pack(fill='x', pady=(0, 12))
        
        tk.Frame(separator_frame, bg='#E0E0E0', height=1).pack(
            side='left', fill='x', expand=True, padx=(0, 12)
        )
        tk.Label(
            separator_frame,
            text='•',
            bg=self.colors['white'],
            fg='#BDBDBD',
            font=tkfont.Font(size=10)
        ).pack(side='left')
        tk.Frame(separator_frame, bg='#E0E0E0', height=1).pack(
            side='left', fill='x', expand=True, padx=(12, 0)
        )
        
        # Información de ayuda mejorada
        help_frame = tk.Frame(content, bg=self.colors['white'])
        help_frame.pack(pady=(0, 10))
        
        help_icon = tk.Label(
            help_frame,
            text='💬',
            font=tkfont.Font(size=18),
            bg=self.colors['white']
        )
        help_icon.pack(pady=(0, 6))
        
        help_title = tk.Label(
            help_frame,
            text='¿Necesita ayuda?',
            font=tkfont.Font(family='Segoe UI', size=11, weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        help_title.pack(pady=(0, 4))
        
        help_desc = tk.Label(
            help_frame,
            text='Contáctenos para soporte técnico',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['white'],
            fg=self.colors['text_secondary']
        )
        help_desc.pack(pady=(0, int(6 * self.scale_factor)))
        
        email_label = tk.Label(
            help_frame,
            text='✉ zunigaezer1@gmail.com',
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale)),
            bg=self.colors['white'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        email_label.pack()
        email_label.bind('<Button-1>', self._show_support_form)
        email_label.bind('<Enter>', lambda e: email_label.config(
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale), underline=True)
        ))
        email_label.bind('<Leave>', lambda e: email_label.config(
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale))
        ))
        
        # Botón de WhatsApp
        whatsapp_label = tk.Label(
            help_frame,
            text='📱 WhatsApp: +51 916275289',
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale)),
            bg=self.colors['white'],
            fg='#25D366',  # Color oficial de WhatsApp
            cursor='hand2'
        )
        whatsapp_label.pack(pady=(4, 0))
        whatsapp_label.bind('<Button-1>', lambda e: self._open_whatsapp())
        whatsapp_label.bind('<Enter>', lambda e: whatsapp_label.config(
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale), underline=True)
        ))
        whatsapp_label.bind('<Leave>', lambda e: whatsapp_label.config(
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale))
        ))
        
        return panel

    def _create_enhanced_input(self, parent, label, icon, placeholder, is_password=False):
        """Crear campo de entrada mejorado responsivo con label, icono y validación visual"""
        container = tk.Frame(parent, bg=self.colors['white'])
        
        # Label del campo (responsivo)
        label_frame = tk.Frame(container, bg=self.colors['white'])
        label_frame.pack(fill='x', pady=(0, int(8 * self.scale_factor)))
        
        label_icon = tk.Label(
            label_frame,
            text=icon,
            font=tkfont.Font(size=int(14 * self.font_scale)),
            bg=self.colors['white'],
            fg=self.colors['text_secondary']
        )
        label_icon.pack(side='left', padx=(0, int(8 * self.scale_factor)))
        
        label_text = tk.Label(
            label_frame,
            text=label,
            font=tkfont.Font(family='Segoe UI', size=int(10 * self.font_scale), weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text'],
            anchor='w'
        )
        label_text.pack(side='left')
        
        # Frame del input con borde mejorado
        input_frame = tk.Frame(
            container,
            bg=self.colors['white'],
            highlightbackground=self.colors['border'],
            highlightcolor=self.colors['primary'],
            highlightthickness=2
        )
        input_frame.pack(fill='x')
        
        # Entry con mejor diseño (responsivo)
        entry = tk.Entry(
            input_frame,
            font=tkfont.Font(family='Segoe UI', size=int(12 * self.font_scale)),
            bg=self.colors['white'],
            fg=self.colors['text'],
            relief='flat',
            borderwidth=0,
            show='•' if is_password else ''
        )
        entry.pack(fill='x', pady=int(12 * self.scale_factor), padx=int(14 * self.scale_factor))
        
        # Guardar referencias
        container.input_frame = input_frame
        container.entry = entry
        container.label_icon = label_icon
        
        # Referencias para los métodos de login
        if is_password:
            self.password_entry = entry
            self.password_frame = input_frame
            
            # Botón toggle para contraseña (responsivo)
            toggle_btn = tk.Label(
                input_frame,
                text='👁',
                bg=self.colors['white'],
                fg=self.colors['text_secondary'],
                cursor='hand2',
                font=tkfont.Font(size=int(16 * self.font_scale))
            )
            toggle_btn.place(relx=1, rely=0.5, anchor='e', x=int(-15 * self.scale_factor))
            toggle_btn.bind('<Button-1>', self._toggle_password_visibility)
            self.toggle_password_btn = toggle_btn
        else:
            self.username_entry = entry
            self.username_frame = input_frame
        
        # Placeholder
        entry.placeholder = placeholder
        entry.default_fg = self.colors['text']
        entry.placeholder_fg = self.colors['text_secondary']
        entry._has_placeholder = True
        
        def on_focus_in(event):
            input_frame.config(highlightbackground=self.colors['primary'])
            if entry._has_placeholder:
                entry.delete(0, 'end')
                entry.config(fg=entry.default_fg)
                if is_password:
                    entry.config(show='•')
                entry._has_placeholder = False
        
        def on_focus_out(event):
            input_frame.config(highlightbackground=self.colors['border'])
            if not entry.get():
                entry.config(fg=entry.placeholder_fg)
                if is_password:
                    entry.config(show='')
                entry.insert(0, placeholder)
                entry._has_placeholder = True
        
        # Guardar referencias a las funciones de evento para restaurarlas después
        entry._focus_in_handler = on_focus_in
        entry._focus_out_handler = on_focus_out
        
        # Wrapper para on_focus_out que verifica si hay login en progreso
        def safe_focus_out(event):
            if not getattr(self, '_login_in_progress', False):
                on_focus_out(event)
        
        entry.bind('<FocusIn>', on_focus_in)
        entry.bind('<FocusOut>', safe_focus_out)
        
        # Inicializar con placeholder
        entry.config(fg=entry.placeholder_fg, show='')
        entry.insert(0, placeholder)
        
        return container

    def _create_role_selector(self, parent):
        """Crear selector de tipo de usuario con combobox elegante"""
        # Contenedor principal con padding
        role_container = tk.Frame(parent, bg=self.colors['white'])
        role_container.pack(fill='x', pady=(0, 18))
        
        # Header con icono y label
        header_frame = tk.Frame(role_container, bg=self.colors['white'])
        header_frame.pack(fill='x', pady=(0, 10))
        
        # Icono y título
        icon_label = tk.Label(
            header_frame,
            text='👥',
            font=tkfont.Font(size=16),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        icon_label.pack(side='left', padx=(0, 8))
        
        title_label = tk.Label(
            header_frame,
            text='Tipo de Usuario',
            font=tkfont.Font(family='Segoe UI', size=11, weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        title_label.pack(side='left')
        
        # Botón de ayuda
        help_btn = tk.Label(
            header_frame,
            text='ⓘ',
            font=tkfont.Font(family='Segoe UI', size=13),
            bg=self.colors['white'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        help_btn.pack(side='right', padx=(8, 0))
        
        # Tooltip de ayuda
        def show_help(event=None):
            messagebox.showinfo(
                '👥 Tipos de Usuario',
                '👨‍💼 Administrador:\n'
                '  ✓ Acceso completo al sistema\n'
                '  ✓ Gestión de usuarios y configuración\n'
                '  ✓ Reportes y análisis avanzados\n'
                '  ✓ Control total de inventario\n\n'
                '👷 Trabajador:\n'
                '  ✓ Acceso a funciones operativas\n'
                '  ✓ Ventas y consultas de inventario\n'
                '  ✓ Registro de transacciones\n'
                '  ✗ Sin acceso a configuración del sistema',
                parent=self.window
            )
        
        help_btn.bind('<Button-1>', show_help)
        
        # Frame del combobox con estilo
        combo_wrapper = tk.Frame(
            role_container,
            bg=self.colors['white'],
            highlightbackground='#E0E0E0',
            highlightcolor=self.colors['primary'],
            highlightthickness=2
        )
        combo_wrapper.pack(fill='x', pady=(0, 0))
        
        # Configurar estilo del combobox
        style = ttk.Style()
        style.theme_use('clam')
        
        # Estilo personalizado con colores mejorados
        style.configure(
            'Login.TCombobox',
            fieldbackground=self.colors['white'],
            background=self.colors['white'],
            foreground=self.colors['text'],
            borderwidth=0,
            relief='flat',
            arrowsize=16,
            padding=12
        )
        
        style.map('Login.TCombobox',
            fieldbackground=[
                ('readonly', self.colors['white']),
                ('disabled', '#F5F5F5')
            ],
            selectbackground=[('readonly', self.colors['white'])],
            selectforeground=[('readonly', self.colors['text'])],
            arrowcolor=[
                ('disabled', '#BDBDBD'),
                ('pressed', self.colors['primary_dark']),
                ('active', self.colors['primary']),
                ('!active', self.colors['text_secondary'])
            ]
        )
        
        # Combobox con mejor presentación
        self.role_combo = ttk.Combobox(
            combo_wrapper,
            values=['👨‍💼  Administrador', '👷  Trabajador'],
            state='readonly',
            style='Login.TCombobox',
            font=tkfont.Font(family='Segoe UI', size=11),
            width=32
        )
        self.role_combo.set('👨‍💼  Administrador')  # Valor por defecto
        self.role_combo.pack(padx=3, pady=3, fill='x')
        
        # Variable para guardar el valor seleccionado
        self.selected_role = tk.StringVar(value='admin')
        
        # Actualizar cuando cambie la selección
        def on_role_change(event=None):
            selection = self.role_combo.get()
            if 'Administrador' in selection:
                self.selected_role.set('admin')
                combo_wrapper.config(highlightbackground=self.colors['primary'], highlightcolor=self.colors['primary'])
            else:
                self.selected_role.set('worker')
                combo_wrapper.config(highlightbackground=self.colors['success'], highlightcolor=self.colors['success'])
        
        self.role_combo.bind('<<ComboboxSelected>>', on_role_change)
        
        # Efectos de focus mejorados
        def on_focus_in(event):
            selection = self.role_combo.get()
            if 'Administrador' in selection:
                combo_wrapper.config(highlightbackground=self.colors['primary'])
            else:
                combo_wrapper.config(highlightbackground=self.colors['success'])
        
        def on_focus_out(event):
            combo_wrapper.config(highlightbackground='#E0E0E0')
        
        self.role_combo.bind('<FocusIn>', on_focus_in)
        self.role_combo.bind('<FocusOut>', on_focus_out)

    def _toggle_password_visibility(self, event=None):
        """Alternar visibilidad de contraseña"""
        if hasattr(self.password_entry, '_has_placeholder') and self.password_entry._has_placeholder:
            return
        
        self._password_visible = not self._password_visible
        
        if self._password_visible:
            self.password_entry.config(show='')
            self.toggle_password_btn.config(text='🙈')
        else:
            self.password_entry.config(show='•')
            self.toggle_password_btn.config(text='👁')

    def _restore_focus_events(self):
        """Restaurar eventos de foco en los campos de entrada"""
        if hasattr(self.username_entry, '_focus_in_handler'):
            self.username_entry.bind('<FocusIn>', self.username_entry._focus_in_handler)
        if hasattr(self.username_entry, '_focus_out_handler'):
            self.username_entry.bind('<FocusOut>', self.username_entry._focus_out_handler)
        if hasattr(self.password_entry, '_focus_in_handler'):
            self.password_entry.bind('<FocusIn>', self.password_entry._focus_in_handler)
        if hasattr(self.password_entry, '_focus_out_handler'):
            self.password_entry.bind('<FocusOut>', self.password_entry._focus_out_handler)

    def _handle_login(self):
        """Manejar el proceso de login"""
        # Limpiar mensaje previo
        self.status_label.config(text='')
        
        # Activar flag para prevenir que FocusOut contraiga los campos
        self._login_in_progress = True
        
        # Verificar si está en lockout
        if self._lockout_remaining > 0:
            self._login_in_progress = False
            messagebox.showwarning(
                "Cuenta Bloqueada",
                f"Su cuenta está temporalmente bloqueada.\n\n"
                f"Tiempo restante: {self._lockout_remaining} segundos.\n\n"
                "Por favor, espere antes de intentar nuevamente.",
                parent=self
            )
            self.status_label.config(
                text=f'⚠️ Cuenta bloqueada. Espere {self._lockout_remaining} segundos.',
                fg=self.colors['danger']
            )
            return
        
        # Obtener valores
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        # Verificar placeholders
        if hasattr(self.username_entry, '_has_placeholder') and self.username_entry._has_placeholder:
            username = ''
        if hasattr(self.password_entry, '_has_placeholder') and self.password_entry._has_placeholder:
            password = ''
        
        # Validar campos vacíos
        if not username or not password:
            self._login_in_progress = False
            messagebox.showwarning(
                "Campos Requeridos",
                "Por favor, ingrese su usuario y contraseña para continuar.",
                parent=self
            )
            self.status_label.config(
                text='⚠️ Por favor, ingrese usuario y contraseña',
                fg=self.colors['warning']
            )
            self._shake_widget(self.status_label)
            
            if not username:
                self._highlight_error(self.username_frame)
                self.username_entry.focus()
            elif not password:
                self._highlight_error(self.password_frame)
                self.password_entry.focus()
            return
        
        # Validar longitud mínima
        if len(username) < 3:
            self._login_in_progress = False
            messagebox.showwarning(
                "Usuario Inválido",
                "El usuario debe tener al menos 3 caracteres.",
                parent=self
            )
            self.status_label.config(
                text='⚠️ El usuario debe tener al menos 3 caracteres',
                fg=self.colors['warning']
            )
            self._highlight_error(self.username_frame)
            return
        
        if len(password) < 4:
            self._restore_focus_events()
            messagebox.showwarning(
                "Contraseña Inválida",
                "La contraseña debe tener al menos 4 caracteres.",
                parent=self
            )
            self.status_label.config(
                text='⚠️ La contraseña debe tener al menos 4 caracteres',
                fg=self.colors['warning']
            )
            self._highlight_error(self.password_frame)
            return
        
        # Mostrar estado de carga
        self._show_loading()
        
        try:
            # Obtener el rol seleccionado
            selected_role = self.selected_role.get()
            role_text = 'Administrador' if selected_role == 'admin' else 'Trabajador'
            
            # Intentar autenticación
            try:
                user = AuthService.login(username, password)
            except Exception as auth_error:
                # Si hay error de autenticación, manejar como login fallido
                if "incorrectos" in str(auth_error).lower() or "authentication" in str(auth_error).lower():
                    self._hide_loading()
                    self._handle_failed_login(username)
                    return
                else:
                    # Otro tipo de error
                    raise auth_error
            
            if user:
                # Verificar que el rol del usuario coincida con la selección
                user_role = user.rol.lower() if hasattr(user, 'rol') else 'trabajador'
                
                # Normalizar roles para comparación
                if selected_role == 'admin' and user_role not in ['admin', 'administrador', 'supervisor']:
                    self._hide_loading()
                    self._login_in_progress = False
                    messagebox.showwarning(
                        "Permisos Insuficientes",
                        f"Este usuario no tiene permisos de {role_text}.\n\n"
                        "Por favor, seleccione el tipo de usuario correcto.",
                        parent=self
                    )
                    self.status_label.config(
                        text=f'⚠️ Este usuario no tiene permisos de {role_text}',
                        fg=self.colors['warning']
                    )
                    self._shake_widget(self.status_label)
                    return
                
                if selected_role == 'worker' and user_role in ['admin', 'administrador', 'supervisor']:
                    self._hide_loading()
                    self._login_in_progress = False
                    messagebox.showwarning(
                        "Tipo de Usuario Incorrecto",
                        f"Este es un usuario {user_role}.\n\n"
                        'Por favor, seleccione "Administrador" como tipo de usuario.',
                        parent=self
                    )
                    self.status_label.config(
                        text=f'⚠️ Este es un usuario {user_role}. Seleccione "Administrador"',
                        fg=self.colors['warning']
                    )
                    self._shake_widget(self.status_label)
                    return
                
                # Login exitoso
                self._login_in_progress = False
                self._failed_attempts = 0
                self.status_label.config(
                    text=f'✓ ¡Bienvenido, {user.nombre}!',
                    fg=self.colors['success']
                )
                
                logger.info(f'Login exitoso: {username} (Rol: {user.rol})')
                
                # Navegar al dashboard
                self.after(800, lambda: self._navigate_to_dashboard(user))
                
        except Exception as e:
            logger.error(f'Error en login: {e}')
            self._hide_loading()
            self._login_in_progress = False
            messagebox.showerror(
                "Error del Sistema",
                f"Ocurrió un error inesperado:\n\n{str(e)}\n\n"
                "Por favor, contacte al administrador del sistema.",
                parent=self
            )
            self.status_label.config(
                text=f'❌ Error del sistema',
                fg=self.colors['danger']
            )
            self._shake_widget(self.status_label)

    def _show_loading(self):
        """Mostrar estado de carga"""
        self._is_loading = True
        self.login_button.config(
            text='Verificando...',
            state='disabled',
            bg=self.colors['text_secondary']
        )
        self.update()

    def _hide_loading(self):
        """Ocultar estado de carga"""
        self._is_loading = False
        self.login_button.config(
            text='Iniciar Sesión',
            state='normal',
            bg=self.colors['primary']
        )

    def _handle_failed_login(self, username):
        """Manejar intento de login fallido"""
        self._failed_attempts += 1
        attempts_left = self._max_attempts - self._failed_attempts
        
        logger.warning(
            f'Intento fallido de login: {username} '
            f'(Intento {self._failed_attempts}/{self._max_attempts})'
        )
        
        self._hide_loading()
        self._login_in_progress = False  # Desactivar flag de login en progreso
        
        if attempts_left > 0:
            # Actualizar mensaje en pantalla primero
            self.status_label.config(
                text=f'❌ Credenciales incorrectas. Le quedan {attempts_left} intento(s).',
                fg=self.colors['danger']
            )
            
            # Resaltar errores
            self._highlight_error(self.password_frame)
            self._shake_widget(self.password_container)
            
            # Limpiar el campo de contraseña de forma segura
            self.password_entry.delete(0, tk.END)
            
            # Forzar actualización de la UI
            self.update_idletasks()
            
            # Mostrar notificación de error con intentos restantes
            messagebox.showerror(
                "Credenciales Incorrectas",
                f"Usuario o contraseña incorrectos.\n\n"
                f"Le quedan {attempts_left} intento(s) antes del bloqueo temporal.",
                parent=self
            )
            
            # Después del messagebox, restaurar el campo con placeholder
            self.password_entry._has_placeholder = True
            self.password_entry.config(fg=self.password_entry.placeholder_fg, show='')
            self.password_entry.insert(0, self.password_entry.placeholder)
            
            # Enfocar el campo de contraseña
            self.after(100, lambda: self.password_entry.focus_set())
        else:
            # Actualizar mensaje primero
            self.status_label.config(
                text=f'🔒 Cuenta bloqueada por {self._lockout_seconds} segundos.',
                fg=self.colors['danger']
            )
            
            # Forzar actualización de la UI
            self.update_idletasks()
            
            # Mostrar notificación de bloqueo
            messagebox.showwarning(
                "Cuenta Bloqueada",
                f"Ha excedido el número máximo de intentos ({self._max_attempts}).\n\n"
                f"Su cuenta será bloqueada temporalmente por {self._lockout_seconds} segundos.\n\n"
                "Por favor, espere antes de intentar nuevamente.",
                parent=self
            )
            # Bloquear temporalmente
            self._start_lockout()

    def _start_lockout(self):
        """Iniciar bloqueo temporal"""
        self._lockout_remaining = self._lockout_seconds
        
        logger.warning(f'Cuenta bloqueada temporalmente por {self._lockout_seconds} segundos')
        
        # Deshabilitar controles
        self.username_entry.config(state='disabled')
        self.password_entry.config(state='disabled')
        self.login_button.config(state='disabled')
        
        self._lockout_tick()

    def _lockout_tick(self):
        """Tick del temporizador de bloqueo"""
        if self._lockout_remaining > 0:
            self.status_label.config(
                text=f'🔒 Cuenta bloqueada. Espere {self._lockout_remaining} segundos.',
                fg=self.colors['danger']
            )
            self._lockout_remaining -= 1
            self.after(1000, self._lockout_tick)
        else:
            self._end_lockout()

    def _end_lockout(self):
        """Finalizar bloqueo temporal"""
        self._failed_attempts = 0
        
        # Rehabilitar controles
        self.username_entry.config(state='normal')
        self.password_entry.config(state='normal')
        self.login_button.config(state='normal')
        
        # Mostrar notificación de desbloqueo
        messagebox.showinfo(
            "Cuenta Desbloqueada",
            "El bloqueo temporal ha finalizado.\n\n"
            "Ahora puede intentar iniciar sesión nuevamente.",
            parent=self
        )
        
        self.status_label.config(
            text='✓ Puede intentar iniciar sesión nuevamente.',
            fg=self.colors['success']
        )
        
        logger.info('Bloqueo temporal finalizado')

    def _highlight_error(self, widget):
        """Resaltar widget con error"""
        original_color = widget.cget('highlightbackground')
        widget.config(
            highlightbackground=self.colors['danger'],
            highlightthickness=3
        )
        
        def restore():
            widget.config(
                highlightbackground=original_color,
                highlightthickness=2
            )
        
        self.after(2500, restore)

    def _shake_widget(self, widget):
        """Animar widget con efecto shake sin romper el layout actual"""
        manager = widget.winfo_manager()
        steps = 8
        distance = 6

        def _normalize_pad(value):
            if isinstance(value, tuple):
                return tuple(int(float(v)) for v in value)
            if isinstance(value, str):
                parts = value.strip().split()
                if len(parts) == 2:
                    return tuple(int(float(p)) for p in parts)
                if parts:
                    return int(float(parts[0]))
            if value in (None, ''):
                return 0
            try:
                return int(float(value))
            except (TypeError, ValueError):
                return 0

        def _apply_offset(value, offset):
            if isinstance(value, tuple):
                left = value[0] + offset
                right = value[1] - offset
                return (max(0, left), max(0, right))
            return max(0, value + offset)

        if manager == 'pack':
            info = widget.pack_info()
            original_padx = _normalize_pad(info.get('padx', 0))

            def shake_pack(count):
                if count == 0:
                    widget.pack_configure(padx=original_padx)
                    return
                offset = distance if count % 2 == 0 else -distance
                widget.pack_configure(padx=_apply_offset(original_padx, offset))
                self.after(50, lambda: shake_pack(count - 1))

            shake_pack(steps)
            return

        if manager == 'grid':
            info = widget.grid_info()
            original_padx = _normalize_pad(info.get('padx', 0))

            def shake_grid(count):
                if count == 0:
                    widget.grid_configure(padx=original_padx)
                    return
                offset = distance if count % 2 == 0 else -distance
                widget.grid_configure(padx=_apply_offset(original_padx, offset))
                self.after(50, lambda: shake_grid(count - 1))

            shake_grid(steps)
            return

        if manager == 'place':
            info = widget.place_info()
            original_x = int(float(info.get('x', widget.winfo_x())))

            def shake_place(count):
                if count == 0:
                    widget.place_configure(x=original_x)
                    return
                offset = distance if count % 2 == 0 else -distance
                widget.place_configure(x=original_x + offset)
                self.after(50, lambda: shake_place(count - 1))

            shake_place(steps)

        # Si el widget no tiene un gestor de geometría compatible, no aplicar shake

    def _navigate_to_dashboard(self, user):
        """Navegar al dashboard según el rol del usuario"""
        from app.router import router
        
        # Registrar acceso en el log
        logger.info(f'Acceso concedido a {user.username} con rol {user.rol}')
        
        # Navegar al dashboard
        router.navigate_to('dashboard', user_role=user.rol)

    def _show_support_form(self, event=None):
        """Mostrar formulario de soporte técnico profesional responsivo"""
        # Calcular tamaño de ventana responsivo
        support_width = int(520 * self.scale_factor)
        support_height = int(750 * self.scale_factor)
        
        # Limitar tamaño máximo
        support_width = min(support_width, 600)
        support_height = min(support_height, int(self.screen_height * 0.9))
        
        # Crear ventana modal
        root_window = self.winfo_toplevel()
        support_window = tk.Toplevel(root_window)
        support_window.title('💬 Soporte Técnico')
        support_window.geometry(f'{support_width}x{support_height}')
        support_window.resizable(False, False)
        support_window.transient(root_window)
        support_window.grab_set()
        support_window.configure(bg='#F5F7FA')
        
        # Centrar ventana
        support_window.update_idletasks()
        x = (support_window.winfo_screenwidth() // 2) - (support_width // 2)
        y = (support_window.winfo_screenheight() // 2) - (support_height // 2)
        support_window.geometry(f'{support_width}x{support_height}+{x}+{y}')
        
        # Contenedor principal (responsivo)
        main_frame = tk.Frame(support_window, bg='#F5F7FA')
        main_frame.pack(fill='both', expand=True, 
                       padx=int(25 * self.scale_factor), 
                       pady=int(20 * self.scale_factor))
        
        # Header (responsivo)
        header_frame = tk.Frame(main_frame, bg=self.colors['white'], relief='flat')
        header_frame.pack(fill='x', pady=(0, int(15 * self.scale_factor)))
        
        header_content = tk.Frame(header_frame, bg=self.colors['white'])
        header_content.pack(fill='x', 
                           padx=int(15 * self.scale_factor), 
                           pady=int(15 * self.scale_factor))
        
        # Icono (responsivo)
        tk.Label(
            header_content,
            text='🎧',
            font=tkfont.Font(size=int(32 * self.font_scale)),
            bg=self.colors['white']
        ).pack(pady=(0, int(6 * self.scale_factor)))
        
        # Título (responsivo)
        tk.Label(
            header_content,
            text='Soporte Técnico',
            font=tkfont.Font(family='Segoe UI', size=int(18 * self.font_scale), weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        ).pack(pady=(0, int(4 * self.scale_factor)))
        
        # Subtítulo (responsivo)
        tk.Label(
            header_content,
            text='¿En qué podemos ayudarte?',
            font=tkfont.Font(family='Segoe UI', size=int(9 * self.font_scale)),
            bg=self.colors['white'],
            fg=self.colors['text_secondary']
        ).pack(pady=(0, int(6 * self.scale_factor)))
        
        # Línea decorativa (responsiva)
        tk.Frame(header_content, bg=self.colors['primary'], height=2, width=int(60 * self.scale_factor)).pack()
        
        # Formulario (responsivo)
        form_frame = tk.Frame(main_frame, bg=self.colors['white'], relief='flat')
        form_frame.pack(fill='both', expand=True)
        
        form_content = tk.Frame(form_frame, bg=self.colors['white'])
        form_content.pack(fill='both', expand=True, 
                         padx=int(15 * self.scale_factor), 
                         pady=int(15 * self.scale_factor))
        
        # Función para crear campos
        def create_field(parent, label_text, icon, placeholder, row, is_text=False):
            # Label
            label_frame = tk.Frame(parent, bg=self.colors['white'])
            label_frame.pack(fill='x', pady=(0 if row == 0 else 0, 4))
            
            tk.Label(
                label_frame,
                text=f'{icon}  {label_text}',
                font=tkfont.Font(family='Segoe UI', size=9, weight='bold'),
                bg=self.colors['white'],
                fg=self.colors['text']
            ).pack(side='left')
            
            tk.Label(
                label_frame,
                text='*',
                font=tkfont.Font(family='Segoe UI', size=9, weight='bold'),
                bg=self.colors['white'],
                fg=self.colors['danger']
            ).pack(side='left', padx=(2, 0))
            
            # Campo
            if is_text:
                field_border = tk.Frame(
                    parent,
                    bg=self.colors['white'],
                    highlightbackground='#D0D0D0',
                    highlightcolor=self.colors['primary'],
                    highlightthickness=2
                )
                field_border.pack(fill='both', expand=True, pady=(0, 8))
                
                field = tk.Text(
                    field_border,
                    font=tkfont.Font(family='Segoe UI', size=9),
                    bg=self.colors['white'],
                    fg=self.colors['text'],
                    relief='flat',
                    height=5,
                    wrap='word',
                    padx=8,
                    pady=6
                )
                field.pack(fill='both', expand=True, padx=2, pady=2)
                
                # Placeholder
                field.insert('1.0', placeholder)
                field.config(fg='#999999')
                
                def on_focus_in(e):
                    if field.get('1.0', 'end-1c') == placeholder:
                        field.delete('1.0', 'end')
                        field.config(fg=self.colors['text'])
                    field_border.config(highlightbackground=self.colors['primary'])
                
                def on_focus_out(e):
                    if not field.get('1.0', 'end-1c').strip():
                        field.insert('1.0', placeholder)
                        field.config(fg='#999999')
                    field_border.config(highlightbackground='#D0D0D0')
                
                field.bind('<FocusIn>', on_focus_in)
                field.bind('<FocusOut>', on_focus_out)
                
            else:
                field_border = tk.Frame(
                    parent,
                    bg=self.colors['white'],
                    highlightbackground='#D0D0D0',
                    highlightcolor=self.colors['primary'],
                    highlightthickness=2
                )
                field_border.pack(fill='x', pady=(0, 8))
                
                field = tk.Entry(
                    field_border,
                    font=tkfont.Font(family='Segoe UI', size=9),
                    bg=self.colors['white'],
                    fg='#999999',
                    relief='flat',
                    borderwidth=0
                )
                field.pack(fill='x', padx=8, pady=8)
                field.insert(0, placeholder)
                
                def on_focus_in(e):
                    if field.get() == placeholder:
                        field.delete(0, tk.END)
                        field.config(fg=self.colors['text'])
                    field_border.config(highlightbackground=self.colors['primary'])
                
                def on_focus_out(e):
                    if not field.get():
                        field.insert(0, placeholder)
                        field.config(fg='#999999')
                    field_border.config(highlightbackground='#D0D0D0')
                
                field.bind('<FocusIn>', on_focus_in)
                field.bind('<FocusOut>', on_focus_out)
            
            return field
        
        # Crear campos
        name_entry = create_field(form_content, 'Nombre Completo', '👤', 'Ej: Juan Pérez', 0)
        email_entry = create_field(form_content, 'Correo Electrónico', '📧', 'ejemplo@correo.com', 1)
        subject_entry = create_field(form_content, 'Asunto', '📋', 'Tema de consulta', 2)
        message_text = create_field(form_content, 'Mensaje', '💬', 'Describe tu consulta aquí...', 3, True)
        
        # Nota
        info_frame = tk.Frame(form_content, bg='#E3F2FD', relief='flat')
        info_frame.pack(fill='x', pady=(0, 10))
        
        info_content = tk.Frame(info_frame, bg='#E3F2FD')
        info_content.pack(padx=10, pady=8)
        
        tk.Label(
            info_content,
            text='ℹ️  Te responderemos en menos de 24 horas',
            font=tkfont.Font(family='Segoe UI', size=8),
            bg='#E3F2FD',
            fg='#1976D2'
        ).pack()
        
        # Botones
        btn_frame = tk.Frame(form_content, bg=self.colors['white'])
        btn_frame.pack(fill='x')
        
        def send_support():
            # Obtener valores
            name = name_entry.get() if isinstance(name_entry, tk.Entry) else name_entry.get('1.0', 'end-1c')
            email = email_entry.get() if isinstance(email_entry, tk.Entry) else email_entry.get('1.0', 'end-1c')
            subject = subject_entry.get() if isinstance(subject_entry, tk.Entry) else subject_entry.get('1.0', 'end-1c')
            message = message_text.get('1.0', 'end-1c').strip()
            
            # Limpiar
            name = name.strip() if name != 'Ej: Juan Pérez' else ''
            email = email.strip() if email != 'ejemplo@correo.com' else ''
            subject = subject.strip() if subject != 'Tema de consulta' else ''
            message = message if message != 'Describe tu consulta aquí...' else ''
            
            # Validaciones
            if not all([name, email, subject, message]):
                messagebox.showwarning(
                    '⚠️ Campos Incompletos',
                    'Por favor complete todos los campos marcados con *',
                    parent=support_window
                )
                return
            
            if '@' not in email or '.' not in email.split('@')[-1]:
                messagebox.showwarning(
                    '⚠️ Email Inválido',
                    'Ingrese un correo válido.',
                    parent=support_window
                )
                return
            
            if len(message) < 10:
                messagebox.showwarning(
                    '⚠️ Mensaje muy corto',
                    'Describa su consulta con más detalle.',
                    parent=support_window
                )
                return
            
            # Mostrar ventana de procesamiento
            support_window.config(cursor='wait')
            send_btn.config(state='disabled', text='📤 Enviando...')
            support_window.update()
            
            try:
                # Intentar enviar el correo
                success, result = self._send_email(name, email, subject, message)
                
                support_window.config(cursor='')
                
                if success:
                    logger.info(f'Solicitud de soporte procesada - {name}, {email}, {subject}')
                    
                    if result:  # Si hay un archivo de log
                        msg_text = (
                            f'¡Gracias {name.split()[0]}!\n\n'
                            f'Tu solicitud fue recibida y guardada.\n\n'
                            f'📝 Registro guardado en:\n{os.path.basename(result)}\n\n'
                            f'Te contactaremos pronto a:\n📧 {email}\n\n'
                            f'También puedes escribirnos directamente a:\n'
                            f'📧 zunigaezer1@gmail.com\n'
                            f'📱 +51 916275289'
                        )
                    else:
                        msg_text = (
                            f'¡Gracias {name.split()[0]}!\n\n'
                            f'Tu mensaje fue enviado exitosamente.\n\n'
                            f'Te responderemos pronto a:\n📧 {email}\n\n'
                            f'También puedes contactarnos:\n'
                            f'📧 zunigaezer1@gmail.com\n'
                            f'📱 +51 916275289'
                        )
                    
                    messagebox.showinfo(
                        '✅ Solicitud Recibida',
                        msg_text,
                        parent=support_window
                    )
                    support_window.destroy()
                else:
                    raise Exception(result)
                    
            except Exception as e:
                support_window.config(cursor='')
                send_btn.config(state='normal', text='📨  Enviar Mensaje')
                
                logger.error(f'Error al procesar soporte: {e}')
                messagebox.showerror(
                    '❌ Error al Enviar',
                    f'Hubo un problema al procesar tu solicitud.\n\n'
                    f'Error: {str(e)}\n\n'
                    f'Por favor, contáctanos directamente:\n'
                    f'📧 zunigaezer1@gmail.com\n'
                    f'📱 +51 916275289',
                    parent=support_window
                )
        
        # Botón Enviar
        send_btn = tk.Button(
            btn_frame,
            text='📨  Enviar Mensaje',
            font=tkfont.Font(family='Segoe UI', size=11, weight='bold'),
            bg=self.colors['primary'],
            fg=self.colors['white'],
            activebackground=self.colors['primary_dark'],
            activeforeground=self.colors['white'],
            relief='flat',
            cursor='hand2',
            command=send_support,
            borderwidth=0,
            padx=25,
            pady=12
        )
        send_btn.pack(side='left', fill='x', expand=True, padx=(0, 6))
        
        send_btn.bind('<Enter>', lambda e: send_btn.config(bg=self.colors['primary_dark']))
        send_btn.bind('<Leave>', lambda e: send_btn.config(bg=self.colors['primary']))
        
        # Botón Cancelar
        cancel_btn = tk.Button(
            btn_frame,
            text='Cancelar',
            font=tkfont.Font(family='Segoe UI', size=11),
            bg='#EEEEEE',
            fg=self.colors['text'],
            activebackground='#E0E0E0',
            relief='flat',
            cursor='hand2',
            command=support_window.destroy,
            borderwidth=0,
            padx=20,
            pady=12
        )
        cancel_btn.pack(side='left', padx=(6, 0))
        
        cancel_btn.bind('<Enter>', lambda e: cancel_btn.config(bg='#E0E0E0'))
        cancel_btn.bind('<Leave>', lambda e: cancel_btn.config(bg='#EEEEEE'))
        
        # Focus
        name_entry.focus()

    def _show_forgot_password(self, event=None):
        """Mostrar información de recuperación de contraseña"""
        messagebox.showinfo(
            'Recuperar Contraseña',
            'Para recuperar su contraseña, contacte al administrador del sistema:\n\n'
            '📧 Email: zunigaezer1@gmail.com\n'
            '📞 Tel: +51 916275289\n\n'
            'Horario de atención: Lunes a Viernes, 9:00 AM - 6:00 PM'
        )

    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        
        # Limpiar y resetear campos
        try:
            self.username_entry.delete(0, tk.END)
            self.username_entry._has_placeholder = True
            self.username_entry.insert(0, self.username_entry.placeholder)
            self.username_entry.config(fg=self.username_entry.placeholder_fg)
            
            self.password_entry.delete(0, tk.END)
            self.password_entry._has_placeholder = True
            self.password_entry.insert(0, self.password_entry.placeholder)
            self.password_entry.config(fg=self.password_entry.placeholder_fg, show='')
            
            self.status_label.config(text='')
            self.username_entry.focus()
            
            self._failed_attempts = 0
            self._lockout_remaining = 0
        except Exception as e:
            logger.error(f'Error al resetear vista de login: {e}')
