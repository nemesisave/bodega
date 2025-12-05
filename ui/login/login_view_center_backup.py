"""Vista de Login Ultra Profesional - Diseño Moderno y Responsivo 100%"""

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
import os
from PIL import Image, ImageTk, ImageDraw, ImageFilter
from app.base_view import BaseView
from ui.components.button import CustomButton
from core.auth import AuthService
from core.logger import logger


class LoginView(BaseView):
    """Vista de inicio de sesión ultra profesional con diseño moderno"""

    def _setup_view(self):
        """Configurar la interfaz de usuario del login"""
        # Paleta de colores moderna y profesional
        self.colors = {
            'primary': '#1E88E5',        # Azul vibrante
            'primary_dark': '#1565C0',   # Azul oscuro
            'primary_light': '#64B5F6',  # Azul claro
            'accent': '#FF6F00',         # Naranja vibrante
            'success': '#43A047',        # Verde
            'danger': '#E53935',         # Rojo
            'warning': '#FB8C00',        # Naranja
            'white': '#FFFFFF',          # Blanco puro
            'light_gray': '#FAFAFA',     # Gris muy claro
            'medium_gray': '#E0E0E0',    # Gris medio
            'dark_gray': '#616161',      # Gris oscuro
            'text': '#212121',           # Texto principal
            'text_secondary': '#757575', # Texto secundario
            'background': '#F5F7FA',     # Fondo principal
            'card': '#FFFFFF',           # Color de tarjetas
            'shadow': '#00000020',       # Sombra suave
            'gradient_start': '#1E88E5', # Inicio del gradiente
            'gradient_end': '#1565C0'    # Fin del gradiente
        }

        # Configuración de seguridad
        self._failed_attempts = 0
        self._max_attempts = 3
        self._lockout_seconds = 30
        self._lockout_remaining = 0
        self._password_visible = False

        # Variables de animación
        self._animation_running = False

        # Crear la interfaz principal
        self._create_responsive_ui()

    def _create_responsive_ui(self):
        """Crear interfaz completamente responsiva"""
        # Contenedor principal con fondo gradiente
        self.main_container = tk.Frame(self, bg=self.colors['background'])
        self.main_container.grid(row=0, column=0, sticky='nsew')
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Canvas para el fondo con gradiente
        self.bg_canvas = tk.Canvas(
            self.main_container,
            bg=self.colors['background'],
            highlightthickness=0
        )
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        # Crear el gradiente de fondo
        self._create_gradient_background()

        # Contenedor central para el formulario
        self.form_container = tk.Frame(
            self.main_container,
            bg=self.colors['card'],
            relief='flat',
            bd=0
        )
        self.form_container.place(relx=0.5, rely=0.5, anchor='center')

        # Crear el formulario de login
        self._create_login_form()

        # Binding para responsividad
        self.main_container.bind('<Configure>', self._on_resize)

    def _create_gradient_background(self):
        """Crear un fondo con gradiente animado"""
        try:
            # Crear patrón de círculos decorativos
            self.bg_canvas.create_oval(
                -100, -100, 200, 200,
                fill=self.colors['primary_light'],
                outline='',
                tags='decoration'
            )
            self.bg_canvas.create_oval(
                -50, 400, 250, 700,
                fill=self.colors['accent'],
                outline='',
                tags='decoration'
            )
            
            # Elementos decorativos adicionales en la esquina superior derecha
            for widget in self.bg_canvas.find_withtag('decoration'):
                self.bg_canvas.itemconfig(widget, state='normal')
        except Exception as e:
            logger.debug(f"Error creando fondo decorativo: {e}")

    def _create_login_form(self):
        """Crear el formulario de login moderno"""
        # Header con logo y título
        self._create_header()

        # Subtítulo amigable
        subtitle = tk.Label(
            self.form_container,
            text='¡Bienvenido de vuelta! Ingresa tus credenciales',
            font=tkfont.Font(family='Segoe UI', size=11),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        )
        subtitle.pack(pady=(0, 30))

        # Campos de entrada
        self._create_input_fields()

        # Opciones (Recordar / Olvidó contraseña)
        self._create_options()

        # Botón de login con estilo moderno
        self._create_login_button()

        # Mensaje de estado
        self.status_label = tk.Label(
            self.form_container,
            text='',
            font=tkfont.Font(family='Segoe UI', size=10),
            bg=self.colors['card'],
            fg=self.colors['danger'],
            wraplength=400
        )
        self.status_label.pack(pady=(15, 10))

        # Footer con información de contacto
        self._create_footer()

    def _create_header(self):
        """Crear header con logo animado"""
        header_frame = tk.Frame(self.form_container, bg=self.colors['card'])
        header_frame.pack(pady=(40, 20))

        # Logo circular con gradiente
        logo_size = 100
        logo_canvas = tk.Canvas(
            header_frame,
            width=logo_size,
            height=logo_size,
            bg=self.colors['card'],
            highlightthickness=0
        )
        logo_canvas.pack()

        # Círculo exterior con gradiente
        logo_canvas.create_oval(
            5, 5, logo_size-5, logo_size-5,
            fill=self.colors['primary'],
            outline=self.colors['primary_light'],
            width=3
        )

        # Icono de tienda
        logo_canvas.create_text(
            logo_size/2, logo_size/2,
            text='🏪',
            font=tkfont.Font(size=40),
            fill=self.colors['white']
        )

        # Título principal con estilo
        title = tk.Label(
            header_frame,
            text='Doña Rosa',
            font=tkfont.Font(family='Segoe UI', size=32, weight='bold'),
            bg=self.colors['card'],
            fg=self.colors['primary']
        )
        title.pack(pady=(15, 5))

        # Subtítulo
        subtitle = tk.Label(
            header_frame,
            text='Sistema de Gestión Comercial',
            font=tkfont.Font(family='Segoe UI', size=12),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        )
        subtitle.pack()

    def _create_input_fields(self):
        """Crear campos de entrada con diseño moderno"""
        # Frame para los campos
        fields_frame = tk.Frame(self.form_container, bg=self.colors['card'])
        fields_frame.pack(fill='x', padx=40, pady=10)

        # Campo de usuario
        self._create_modern_input(
            fields_frame,
            label='Usuario',
            icon='👤',
            placeholder='Ingrese su usuario',
            is_password=False,
            row=0
        )

        # Espacio entre campos
        tk.Frame(fields_frame, bg=self.colors['card'], height=20).pack()

        # Campo de contraseña
        self._create_modern_input(
            fields_frame,
            label='Contraseña',
            icon='🔒',
            placeholder='Ingrese su contraseña',
            is_password=True,
            row=1
        )

    def _create_modern_input(self, parent, label, icon, placeholder, is_password, row):
        """Crear un campo de entrada moderno con animaciones"""
        # Contenedor del campo
        field_container = tk.Frame(parent, bg=self.colors['card'])
        field_container.pack(fill='x', pady=5)

        # Label con icono
        label_frame = tk.Frame(field_container, bg=self.colors['card'])
        label_frame.pack(fill='x', pady=(0, 8))

        icon_label = tk.Label(
            label_frame,
            text=icon,
            font=tkfont.Font(size=14),
            bg=self.colors['card']
        )
        icon_label.pack(side='left', padx=(0, 8))

        label_text = tk.Label(
            label_frame,
            text=label,
            font=tkfont.Font(family='Segoe UI', size=11, weight='bold'),
            bg=self.colors['card'],
            fg=self.colors['text']
        )
        label_text.pack(side='left')

        # Frame para el input con borde redondeado simulado
        input_frame = tk.Frame(
            field_container,
            bg=self.colors['white'],
            highlightbackground=self.colors['medium_gray'],
            highlightthickness=2,
            highlightcolor=self.colors['primary']
        )
        input_frame.pack(fill='x')

        # Entry con padding
        entry = tk.Entry(
            input_frame,
            font=tkfont.Font(family='Segoe UI', size=12),
            bg=self.colors['white'],
            fg=self.colors['text'],
            relief='flat',
            bd=10,
            insertbackground=self.colors['primary']
        )
        entry.pack(side='left', fill='both', expand=True)

        # Guardar referencia
        if is_password:
            self.password_entry = entry
            self.password_frame = input_frame
            
            # Botón para mostrar/ocultar contraseña
            toggle_frame = tk.Frame(input_frame, bg=self.colors['white'])
            toggle_frame.pack(side='right', padx=10)

            self.toggle_btn = tk.Label(
                toggle_frame,
                text='👁',
                font=tkfont.Font(size=16),
                bg=self.colors['white'],
                cursor='hand2'
            )
            self.toggle_btn.pack()
            self.toggle_btn.bind('<Button-1>', self._toggle_password_visibility)
        else:
            self.username_entry = entry
            self.username_frame = input_frame

        # Configurar placeholder
        self._set_placeholder(entry, placeholder, is_password)

        # Efectos de foco con animación
        def on_focus_in(e):
            input_frame.config(
                highlightbackground=self.colors['primary'],
                highlightthickness=2
            )
            if hasattr(entry, '_has_placeholder') and entry._has_placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=self.colors['text'])
                if is_password:
                    entry.config(show='•')
                entry._has_placeholder = False

        def on_focus_out(e):
            input_frame.config(
                highlightbackground=self.colors['medium_gray'],
                highlightthickness=2
            )
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=self.colors['text_secondary'])
                if is_password:
                    entry.config(show='')
                entry._has_placeholder = True

        entry.bind('<FocusIn>', on_focus_in)
        entry.bind('<FocusOut>', on_focus_out)
        entry.bind('<Return>', lambda e: self._handle_login())

    def _set_placeholder(self, entry, placeholder, is_password):
        """Configurar placeholder para un entry"""
        entry._placeholder = placeholder
        entry._has_placeholder = True
        entry._is_password = is_password
        
        entry.insert(0, placeholder)
        entry.config(fg=self.colors['text_secondary'])

    def _create_options(self):
        """Crear opciones de recordar y olvidó contraseña"""
        options_frame = tk.Frame(self.form_container, bg=self.colors['card'])
        options_frame.pack(fill='x', padx=40, pady=(15, 0))

        # Recordarme
        remember_frame = tk.Frame(options_frame, bg=self.colors['card'])
        remember_frame.pack(side='left')

        self.remember_var = tk.BooleanVar(value=False)
        remember_check = tk.Checkbutton(
            remember_frame,
            text='Recordarme',
            variable=self.remember_var,
            bg=self.colors['card'],
            fg=self.colors['text'],
            font=tkfont.Font(family='Segoe UI', size=10),
            activebackground=self.colors['card'],
            selectcolor=self.colors['white']
        )
        remember_check.pack()

        # Olvidó contraseña
        forgot_label = tk.Label(
            options_frame,
            text='¿Olvidó su contraseña?',
            font=tkfont.Font(family='Segoe UI', size=10),
            bg=self.colors['card'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        forgot_label.pack(side='right')
        forgot_label.bind('<Button-1>', self._show_forgot_password)

        # Efecto hover
        def on_enter(e):
            forgot_label.config(fg=self.colors['primary_dark'], font=tkfont.Font(family='Segoe UI', size=10, underline=True))
        
        def on_leave(e):
            forgot_label.config(fg=self.colors['primary'], font=tkfont.Font(family='Segoe UI', size=10))

        forgot_label.bind('<Enter>', on_enter)
        forgot_label.bind('<Leave>', on_leave)

    def _create_login_button(self):
        """Crear botón de login con estilo moderno y gradiente"""
        button_frame = tk.Frame(self.form_container, bg=self.colors['card'])
        button_frame.pack(fill='x', padx=40, pady=(30, 10))

        # Canvas para botón con gradiente
        btn_height = 50
        btn_canvas = tk.Canvas(
            button_frame,
            height=btn_height,
            bg=self.colors['card'],
            highlightthickness=0
        )
        btn_canvas.pack(fill='x')

        # Crear botón con efecto
        def create_button_gradient(width):
            # Rectángulo principal con bordes redondeados (simulado)
            x0, y0, x1, y1 = 5, 5, width-5, btn_height-5
            
            # Fondo del botón
            btn_canvas.create_rectangle(
                x0, y0, x1, y1,
                fill=self.colors['primary'],
                outline='',
                tags='button_bg'
            )
            
            # Texto del botón
            btn_canvas.create_text(
                width/2, btn_height/2,
                text='INICIAR SESIÓN',
                font=tkfont.Font(family='Segoe UI', size=12, weight='bold'),
                fill=self.colors['white'],
                tags='button_text'
            )

        # Dibujar botón inicial
        btn_canvas.bind('<Configure>', lambda e: create_button_gradient(e.width))
        create_button_gradient(400)

        # Efectos de hover y click
        def on_button_enter(e):
            btn_canvas.itemconfig('button_bg', fill=self.colors['primary_dark'])
            btn_canvas.config(cursor='hand2')

        def on_button_leave(e):
            btn_canvas.itemconfig('button_bg', fill=self.colors['primary'])
            btn_canvas.config(cursor='')

        def on_button_click(e):
            # Efecto de click
            btn_canvas.itemconfig('button_bg', fill=self.colors['primary_light'])
            btn_canvas.after(100, lambda: btn_canvas.itemconfig('button_bg', fill=self.colors['primary']))
            self._handle_login()

        btn_canvas.bind('<Enter>', on_button_enter)
        btn_canvas.bind('<Leave>', on_button_leave)
        btn_canvas.bind('<Button-1>', on_button_click)

        self.login_button_canvas = btn_canvas

    def _create_footer(self):
        """Crear footer con información de contacto"""
        footer_frame = tk.Frame(self.form_container, bg=self.colors['card'])
        footer_frame.pack(pady=(20, 40))

        # Línea decorativa
        separator = tk.Frame(footer_frame, height=1, bg=self.colors['medium_gray'])
        separator.pack(fill='x', padx=40, pady=(0, 15))

        # Información de ayuda
        help_label = tk.Label(
            footer_frame,
            text='¿Necesita ayuda?',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        )
        help_label.pack()

        # Email de contacto
        email_label = tk.Label(
            footer_frame,
            text='admin@donarosa.com',
            font=tkfont.Font(family='Segoe UI', size=10, weight='bold'),
            bg=self.colors['card'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        email_label.pack(pady=(5, 5))

        # Teléfono
        phone_label = tk.Label(
            footer_frame,
            text='Tel: (01) 234-5678',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        )
        phone_label.pack()

        # Versión
        version_label = tk.Label(
            footer_frame,
            text='v1.0.0',
            font=tkfont.Font(family='Segoe UI', size=8),
            bg=self.colors['card'],
            fg=self.colors['text_secondary']
        )
        version_label.pack(pady=(10, 0))

    def _toggle_password_visibility(self, event=None):
        """Alternar visibilidad de contraseña"""
        if hasattr(self.password_entry, '_has_placeholder') and self.password_entry._has_placeholder:
            return
        
        self._password_visible = not self._password_visible
        
        if self._password_visible:
            self.password_entry.config(show='')
            self.toggle_btn.config(text='🙈')
        else:
            self.password_entry.config(show='•')
            self.toggle_btn.config(text='👁')

    def _handle_login(self):
        """Manejar el proceso de login con animaciones"""
        # Limpiar mensaje previo
        self.status_label.config(text='', fg=self.colors['danger'])
        
        # Verificar si está en lockout
        if self._lockout_remaining > 0:
            self._show_error(f'Cuenta bloqueada. Espere {self._lockout_remaining} segundos.')
            return
        
        # Obtener valores
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        # Verificar placeholders
        if hasattr(self.username_entry, '_has_placeholder') and self.username_entry._has_placeholder:
            username = ''
        if hasattr(self.password_entry, '_has_placeholder') and self.password_entry._has_placeholder:
            password = ''
        
        # Validaciones con mensajes amigables
        if not username or not password:
            self._show_error('Por favor, complete todos los campos')
            if not username:
                self._highlight_field(self.username_frame)
                self.username_entry.focus()
            elif not password:
                self._highlight_field(self.password_frame)
                self.password_entry.focus()
            return
        
        if len(username) < 3:
            self._show_error('El usuario debe tener al menos 3 caracteres')
            self._highlight_field(self.username_frame)
            return
        
        if len(password) < 4:
            self._show_error('La contraseña debe tener al menos 4 caracteres')
            self._highlight_field(self.password_frame)
            return
        
        # Mostrar indicador de carga
        self._show_loading(True)
        
        try:
            # Intentar autenticación
            user = AuthService.login(username, password)
            
            if user:
                # Login exitoso
                self._failed_attempts = 0
                self._show_success(f'¡Bienvenido, {user.nombre}!')
                
                logger.info(f'Login exitoso: {username} (Rol: {user.rol})')
                
                # Navegar al dashboard después de una breve pausa
                self.after(800, lambda: self._navigate_to_dashboard(user))
            else:
                # Login fallido
                self._handle_failed_login(username)
                
        except Exception as e:
            logger.error(f'Error en login: {e}')
            self._show_error('Error al conectar con el sistema. Intente nuevamente.')
        finally:
            self._show_loading(False)

    def _show_loading(self, show):
        """Mostrar/ocultar indicador de carga"""
        if show:
            self.login_button_canvas.itemconfig('button_text', text='VERIFICANDO...')
            self.login_button_canvas.itemconfig('button_bg', fill=self.colors['text_secondary'])
            self.login_button_canvas.unbind('<Button-1>')
        else:
            self.login_button_canvas.itemconfig('button_text', text='INICIAR SESIÓN')
            self.login_button_canvas.itemconfig('button_bg', fill=self.colors['primary'])
            self.login_button_canvas.bind('<Button-1>', lambda e: self._handle_login())

    def _show_error(self, message):
        """Mostrar mensaje de error con animación"""
        self.status_label.config(text=f'⚠ {message}', fg=self.colors['danger'])
        self._shake_widget(self.status_label)

    def _show_success(self, message):
        """Mostrar mensaje de éxito"""
        self.status_label.config(text=f'✓ {message}', fg=self.colors['success'])

    def _handle_failed_login(self, username):
        """Manejar intento de login fallido"""
        self._failed_attempts += 1
        attempts_left = self._max_attempts - self._failed_attempts
        
        logger.warning(f'Intento fallido: {username} ({self._failed_attempts}/{self._max_attempts})')
        
        if attempts_left > 0:
            self._show_error(f'Usuario o contraseña incorrectos. {attempts_left} intento(s) restante(s).')
            
            # Limpiar contraseña
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, self.password_entry._placeholder)
            self.password_entry.config(fg=self.colors['text_secondary'], show='')
            self.password_entry._has_placeholder = True
            
            self._highlight_field(self.password_frame)
        else:
            # Bloquear temporalmente
            self._start_lockout()

    def _start_lockout(self):
        """Iniciar bloqueo temporal"""
        self._lockout_remaining = self._lockout_seconds
        
        logger.warning(f'Cuenta bloqueada por {self._lockout_seconds} segundos')
        
        # Deshabilitar controles
        self.username_entry.config(state='disabled')
        self.password_entry.config(state='disabled')
        
        self._lockout_tick()

    def _lockout_tick(self):
        """Tick del temporizador de bloqueo"""
        if self._lockout_remaining > 0:
            self._show_error(f'Cuenta bloqueada. Espere {self._lockout_remaining} segundos.')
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
        
        self._show_success('Puede intentar iniciar sesión nuevamente.')
        logger.info('Bloqueo temporal finalizado')

    def _highlight_field(self, frame):
        """Resaltar campo con error"""
        original_color = frame.cget('highlightbackground')
        frame.config(
            highlightbackground=self.colors['danger'],
            highlightthickness=2
        )
        
        def restore():
            frame.config(
                highlightbackground=self.colors['medium_gray'],
                highlightthickness=2
            )
        
        self.after(2000, restore)

    def _shake_widget(self, widget):
        """Animar widget con efecto shake"""
        def shake(count, distance=5):
            if count > 0:
                # Mover ligeramente
                current_x = widget.winfo_x()
                offset = distance if count % 2 == 0 else -distance
                widget.place_configure(x=current_x + offset)
                self.after(50, lambda: shake(count - 1, distance))
        
        try:
            shake(6)
        except:
            pass

    def _navigate_to_dashboard(self, user):
        """Navegar al dashboard"""
        from app.router import router
        logger.info(f'Navegando al dashboard: {user.username} ({user.rol})')
        router.navigate_to('dashboard', user_role=user.rol)

    def _show_forgot_password(self, event=None):
        """Mostrar información de recuperación"""
        messagebox.showinfo(
            'Recuperar Contraseña',
            'Para recuperar su contraseña, contacte al administrador:\n\n'
            '📧 Email: admin@donarosa.com\n'
            '📱 Tel: (01) 234-5678\n\n'
            'El administrador le asignará una nueva contraseña.'
        )

    def _on_resize(self, event=None):
        """Manejar redimensionamiento responsivo"""
        try:
            # Obtener tamaño actual
            width = self.main_container.winfo_width()
            height = self.main_container.winfo_height()
            
            if width < 10 or height < 10:
                return
            
            # Ajustar tamaño del formulario según ventana
            if width < 600:
                form_width = width - 40
            elif width < 900:
                form_width = 500
            else:
                form_width = 550
            
            # Aplicar nuevo tamaño
            self.form_container.config(width=form_width)
            
            # Redibujar decoraciones del fondo
            self.bg_canvas.delete('decoration')
            scale = width / 800
            
            self.bg_canvas.create_oval(
                -100*scale, -100*scale, 200*scale, 200*scale,
                fill=self.colors['primary_light'],
                outline='',
                tags='decoration'
            )
            self.bg_canvas.create_oval(
                width-150*scale, height-150*scale, 
                width+50*scale, height+50*scale,
                fill=self.colors['accent'],
                outline='',
                tags='decoration'
            )
            
            # Mover decoraciones al fondo
            self.bg_canvas.tag_lower('decoration')
            
        except Exception as e:
            logger.debug(f'Error en resize: {e}')

    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        
        # Resetear campos
        try:
            self.username_entry.delete(0, tk.END)
            self.username_entry.insert(0, self.username_entry._placeholder)
            self.username_entry.config(fg=self.colors['text_secondary'])
            self.username_entry._has_placeholder = True
            
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, self.password_entry._placeholder)
            self.password_entry.config(fg=self.colors['text_secondary'], show='')
            self.password_entry._has_placeholder = True
            
            self.status_label.config(text='')
            self.username_entry.focus()
            
            # Trigger resize
            self._on_resize()
        except Exception as e:
            logger.error(f'Error al resetear vista de login: {e}')
