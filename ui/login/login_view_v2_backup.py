"""Vista de Login profesional con validaciones avanzadas y UI moderna"""

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
import os
from PIL import Image, ImageTk
from app.base_view import BaseView
from ui.components.button import CustomButton
from core.auth import AuthService
from core.logger import logger


class LoginView(BaseView):
    """Vista de inicio de sesión profesional y optimizada"""

    def _setup_view(self):
        """Configurar la interfaz de usuario del login"""
        # Paleta de colores profesional
        self.colors = {
            'primary': '#2C73D2',
            'success': '#2E7D32',
            'danger': '#DC3545',
            'warning': '#FFA726',
            'white': '#FFFFFF',
            'light_gray': '#F5F5F5',
            'dark_gray': '#424242',
            'text': '#212121',
            'border': '#E0E0E0'
        }

        # Configuración de seguridad
        self._failed_attempts = 0
        self._max_attempts = 3
        self._lockout_seconds = 30
        self._lockout_remaining = 0
        self._password_visible = False

        # Crear la interfaz principal
        self._create_login_ui()

    def _create_login_ui(self):
        """Crear la interfaz de login moderna"""
        # Contenedor principal
        main_container = tk.Frame(self, bg=self.colors['light_gray'])
        main_container.grid(row=0, column=0, sticky='nsew')
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # División en dos paneles
        left_panel = self._create_left_panel(main_container)
        right_panel = self._create_right_panel(main_container)

        left_panel.grid(row=0, column=0, sticky='nsew')
        right_panel.grid(row=0, column=1, sticky='nsew')

        main_container.grid_columnconfigure(0, weight=3, minsize=400)
        main_container.grid_columnconfigure(1, weight=2, minsize=450)
        main_container.grid_rowconfigure(0, weight=1)

    def _create_left_panel(self, parent):
        """Crear panel izquierdo con imagen y branding"""
        panel = tk.Frame(parent, bg='#1A237E')
        
        # Intentar cargar imagen de fondo
        self._load_background_image(panel)
        
        # Contenedor de información
        info_frame = tk.Frame(panel, bg='#1A237E')
        info_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Logo/Icono
        icon_label = tk.Label(
            info_frame,
            text='🏪',
            font=tkfont.Font(size=64),
            bg='#1A237E',
            fg=self.colors['white']
        )
        icon_label.pack(pady=(0, 20))
        
        # Título del sistema
        title_label = tk.Label(
            info_frame,
            text='Doña Rosa',
            font=tkfont.Font(family='Segoe UI', size=32, weight='bold'),
            bg='#1A237E',
            fg=self.colors['white']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            info_frame,
            text='Sistema Integral de Gestión Comercial',
            font=tkfont.Font(family='Segoe UI', size=14),
            bg='#1A237E',
            fg='#E3F2FD'
        )
        subtitle_label.pack(pady=(10, 30))
        
        # Características principales
        features = [
            '✓ Gestión de Inventario',
            '✓ Control de Ventas',
            '✓ Administración de Proveedores',
            '✓ Reportes en Tiempo Real'
        ]
        
        for feature in features:
            feature_label = tk.Label(
                info_frame,
                text=feature,
                font=tkfont.Font(family='Segoe UI', size=11),
                bg='#1A237E',
                fg='#BBDEFB',
                anchor='w'
            )
            feature_label.pack(anchor='w', pady=5)
        
        return panel

    def _load_background_image(self, panel):
        """Cargar imagen de fondo si existe"""
        try:
            img_paths = [
                os.path.join('assets', 'images', 'login_bg.jpg'),
                os.path.join('assets', 'images', 'login_bg.png')
            ]
            
            for img_path in img_paths:
                if os.path.exists(img_path):
                    def set_bg(event=None):
                        try:
                            w = max(400, panel.winfo_width())
                            h = max(400, panel.winfo_height())
                            img = Image.open(img_path).resize((w, h), Image.LANCZOS)
                            
                            # Overlay oscuro para mejor contraste
                            overlay = Image.new('RGBA', img.size, (26, 35, 126, 180))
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

    def _create_right_panel(self, parent):
        """Crear panel derecho con formulario de login"""
        panel = tk.Frame(parent, bg=self.colors['white'])
        
        # Card centrada
        card = tk.Frame(panel, bg=self.colors['white'])
        card.place(relx=0.5, rely=0.5, anchor='center', width=400)
        
        # Avatar/Icono de usuario
        avatar_size = 80
        avatar_canvas = tk.Canvas(
            card,
            width=avatar_size,
            height=avatar_size,
            bg=self.colors['white'],
            highlightthickness=0
        )
        avatar_canvas.pack(pady=(0, 30))
        
        # Círculo de avatar
        avatar_canvas.create_oval(
            2, 2, avatar_size-2, avatar_size-2,
            fill=self.colors['primary'],
            outline=''
        )
        avatar_canvas.create_text(
            avatar_size/2, avatar_size/2,
            text='👤',
            font=tkfont.Font(size=36),
            fill=self.colors['white']
        )
        
        # Título del formulario
        title_label = tk.Label(
            card,
            text='Iniciar Sesión',
            font=tkfont.Font(family='Segoe UI', size=24, weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = tk.Label(
            card,
            text='Ingrese sus credenciales para acceder',
            font=tkfont.Font(family='Segoe UI', size=11),
            bg=self.colors['white'],
            fg=self.colors['dark_gray']
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Campo de usuario
        self._create_input_field(
            card,
            label='Usuario',
            placeholder='Ingrese su usuario',
            icon='👤',
            is_password=False
        )
        
        # Campo de contraseña
        self._create_input_field(
            card,
            label='Contraseña',
            placeholder='Ingrese su contraseña',
            icon='🔒',
            is_password=True
        )
        
        # Opciones: Recordar / Olvidó contraseña
        options_frame = tk.Frame(card, bg=self.colors['white'])
        options_frame.pack(fill='x', pady=(10, 20))
        
        self.remember_var = tk.BooleanVar(value=False)
        remember_check = tk.Checkbutton(
            options_frame,
            text='Recordarme',
            variable=self.remember_var,
            bg=self.colors['white'],
            font=tkfont.Font(family='Segoe UI', size=10)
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
        
        # Mensaje de estado
        self.status_label = tk.Label(
            card,
            text='',
            font=tkfont.Font(family='Segoe UI', size=10),
            bg=self.colors['white'],
            fg=self.colors['danger'],
            wraplength=350
        )
        self.status_label.pack(pady=(0, 15))
        
        # Botón de login
        self.login_button = CustomButton(
            card,
            text='Iniciar Sesión',
            command=self._handle_login,
            style='Accent.TButton'
        )
        self.login_button.pack(fill='x', pady=(0, 20), ipady=12)
        
        # Información de contacto
        contact_frame = tk.Frame(card, bg=self.colors['white'])
        contact_frame.pack(pady=(20, 0))
        
        contact_label = tk.Label(
            contact_frame,
            text='¿Necesita ayuda? Contacte al administrador',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['white'],
            fg=self.colors['dark_gray']
        )
        contact_label.pack()
        
        email_label = tk.Label(
            contact_frame,
            text='admin@donarosa.com',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['white'],
            fg=self.colors['primary'],
            cursor='hand2'
        )
        email_label.pack()
        
        # Versión
        version_label = tk.Label(
            card,
            text='v1.0.0',
            font=tkfont.Font(family='Segoe UI', size=9),
            bg=self.colors['white'],
            fg=self.colors['dark_gray']
        )
        version_label.pack(pady=(15, 0))
        
        return panel

    def _create_input_field(self, parent, label, placeholder, icon, is_password):
        """Crear campo de entrada con etiqueta y estilos"""
        # Frame contenedor
        field_frame = tk.Frame(parent, bg=self.colors['white'])
        field_frame.pack(fill='x', pady=(0, 15))
        
        # Etiqueta
        label_frame = tk.Frame(field_frame, bg=self.colors['white'])
        label_frame.pack(fill='x', pady=(0, 5))
        
        label_icon = tk.Label(
            label_frame,
            text=icon,
            bg=self.colors['white'],
            font=tkfont.Font(size=12)
        )
        label_icon.pack(side='left', padx=(0, 8))
        
        label_text = tk.Label(
            label_frame,
            text=label,
            font=tkfont.Font(family='Segoe UI', size=11, weight='bold'),
            bg=self.colors['white'],
            fg=self.colors['text']
        )
        label_text.pack(side='left')
        
        # Frame para el input
        input_frame = tk.Frame(
            field_frame,
            bg=self.colors['white'],
            highlightbackground=self.colors['border'],
            highlightthickness=1,
            highlightcolor=self.colors['primary']
        )
        input_frame.pack(fill='x')
        
        # Entry
        entry = tk.Entry(
            input_frame,
            font=tkfont.Font(family='Segoe UI', size=12),
            bg=self.colors['white'],
            fg=self.colors['text'],
            relief='flat',
            bd=5
        )
        entry.pack(side='left', fill='both', expand=True)
        
        # Guardar referencia
        if is_password:
            self.password_entry = entry
            self.password_frame = input_frame
            
            # Botón para mostrar/ocultar contraseña
            toggle_btn = tk.Label(
                input_frame,
                text='👁',
                bg=self.colors['white'],
                cursor='hand2',
                font=tkfont.Font(size=14)
            )
            toggle_btn.pack(side='right', padx=(5, 10))
            toggle_btn.bind('<Button-1>', self._toggle_password_visibility)
            self.toggle_password_btn = toggle_btn
        else:
            self.username_entry = entry
            self.username_frame = input_frame
        
        # Placeholder
        self._set_placeholder(entry, placeholder, is_password)
        
        # Bindings
        entry.bind('<Return>', lambda e: self._handle_login())
        entry.bind('<FocusIn>', lambda e: self._on_focus_in(input_frame))
        entry.bind('<FocusOut>', lambda e: self._on_focus_out(input_frame))

    def _set_placeholder(self, entry, placeholder, is_password):
        """Configurar placeholder para un entry"""
        entry._placeholder = placeholder
        entry._has_placeholder = True
        entry._is_password = is_password
        
        entry.insert(0, placeholder)
        entry.config(fg=self.colors['dark_gray'])
        
        def on_focus_in(e):
            if entry._has_placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=self.colors['text'])
                if is_password:
                    entry.config(show='•')
                entry._has_placeholder = False
        
        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=self.colors['dark_gray'])
                if is_password:
                    entry.config(show='')
                entry._has_placeholder = True
        
        entry.bind('<FocusIn>', on_focus_in, add='+')
        entry.bind('<FocusOut>', on_focus_out, add='+')

    def _on_focus_in(self, frame):
        """Resaltar borde al enfocar"""
        frame.config(highlightcolor=self.colors['primary'], highlightthickness=2)

    def _on_focus_out(self, frame):
        """Restaurar borde al desenfocar"""
        frame.config(highlightcolor=self.colors['border'], highlightthickness=1)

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

    def _handle_login(self):
        """Manejar el proceso de login"""
        # Limpiar mensaje previo
        self.status_label.config(text='')
        
        # Verificar si está en lockout
        if self._lockout_remaining > 0:
            self.status_label.config(
                text=f'Cuenta bloqueada. Espere {self._lockout_remaining} segundos.',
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
            self.status_label.config(
                text='Por favor, ingrese usuario y contraseña',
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
            self.status_label.config(
                text='El usuario debe tener al menos 3 caracteres',
                fg=self.colors['warning']
            )
            self._highlight_error(self.username_frame)
            return
        
        if len(password) < 4:
            self.status_label.config(
                text='La contraseña debe tener al menos 4 caracteres',
                fg=self.colors['warning']
            )
            self._highlight_error(self.password_frame)
            return
        
        # Deshabilitar botón durante el login
        self.login_button.config(state='disabled')
        original_text = self.login_button.cget('text')
        
        try:
            self.login_button.set_text('Verificando...')
        except:
            pass
        
        self.update()
        
        try:
            # Intentar autenticación
            user = AuthService.login(username, password)
            
            if user:
                # Login exitoso
                self._failed_attempts = 0
                self.status_label.config(
                    text=f'¡Bienvenido, {user.nombre}!',
                    fg=self.colors['success']
                )
                
                logger.info(f'Login exitoso: {username} (Rol: {user.rol})')
                
                # Navegar al dashboard
                self.after(500, lambda: self._navigate_to_dashboard(user))
            else:
                # Login fallido
                self._handle_failed_login(username)
                
        except Exception as e:
            logger.error(f'Error en login: {e}')
            self.status_label.config(
                text=f'Error al iniciar sesión: {str(e)}',
                fg=self.colors['danger']
            )
            self._shake_widget(self.status_label)
        finally:
            # Rehabilitar botón
            self.login_button.config(state='normal')
            try:
                self.login_button.set_text(original_text)
            except:
                pass

    def _handle_failed_login(self, username):
        """Manejar intento de login fallido"""
        self._failed_attempts += 1
        attempts_left = self._max_attempts - self._failed_attempts
        
        logger.warning(
            f'Intento fallido de login: {username} '
            f'(Intento {self._failed_attempts}/{self._max_attempts})'
        )
        
        if attempts_left > 0:
            self.status_label.config(
                text=f'Credenciales incorrectas. Le quedan {attempts_left} intento(s).',
                fg=self.colors['danger']
            )
            
            # Limpiar contraseña
            self.password_entry.delete(0, tk.END)
            self.password_entry._has_placeholder = True
            self.password_entry.insert(0, self.password_entry._placeholder)
            self.password_entry.config(fg=self.colors['dark_gray'], show='')
            
            self._highlight_error(self.password_frame)
            self._shake_widget(self.password_frame)
        else:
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
                text=f'Cuenta bloqueada. Espere {self._lockout_remaining} segundos.',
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
        
        self.status_label.config(
            text='Puede intentar iniciar sesión nuevamente.',
            fg=self.colors['success']
        )
        
        logger.info('Bloqueo temporal finalizado')

    def _highlight_error(self, widget):
        """Resaltar widget con error"""
        original_color = widget.cget('highlightbackground')
        widget.config(
            highlightbackground=self.colors['danger'],
            highlightthickness=2
        )
        
        def restore():
            widget.config(
                highlightbackground=original_color,
                highlightthickness=1
            )
        
        self.after(2000, restore)

    def _shake_widget(self, widget):
        """Animar widget con efecto shake"""
        def shake(count, distance=5):
            if count > 0:
                x = widget.winfo_x()
                offset = distance if count % 2 == 0 else -distance
                widget.place(x=x + offset)
                self.after(50, lambda: shake(count - 1, distance))
            else:
                # Restaurar posición
                try:
                    widget.place_forget()
                    widget.pack()
                except:
                    pass
        
        # Solo shake si el widget está visible
        try:
            if widget.winfo_viewable():
                shake(6)
        except:
            pass

    def _navigate_to_dashboard(self, user):
        """Navegar al dashboard según el rol del usuario"""
        from app.router import router
        
        # Registrar acceso en el log
        logger.info(f'Acceso concedido a {user.username} con rol {user.rol}')
        
        # Navegar al dashboard
        router.navigate_to('dashboard', user_role=user.rol)

    def _show_forgot_password(self, event=None):
        """Mostrar información de recuperación de contraseña"""
        messagebox.showinfo(
            'Recuperar Contraseña',
            'Para recuperar su contraseña, contacte al administrador del sistema:\n\n'
            'Email: admin@donarosa.com\n'
            'Tel: (01) 234-5678'
        )

    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        
        # Limpiar y resetear campos
        try:
            self.username_entry.delete(0, tk.END)
            self.username_entry._has_placeholder = True
            self.username_entry.insert(0, self.username_entry._placeholder)
            self.username_entry.config(fg=self.colors['dark_gray'])
            
            self.password_entry.delete(0, tk.END)
            self.password_entry._has_placeholder = True
            self.password_entry.insert(0, self.password_entry._placeholder)
            self.password_entry.config(fg=self.colors['dark_gray'], show='')
            
            self.status_label.config(text='')
            self.username_entry.focus()
        except Exception as e:
            logger.error(f'Error al resetear vista de login: {e}')
