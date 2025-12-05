import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont
import os
from PIL import Image, ImageTk, ImageDraw, ImageFont
from app.base_view import BaseView
from ui.components.button import CustomButton, IconButton
from ui.login.icon_assets import ensure_icons
from core.auth import AuthService
from core.logger import logger

class LoginView(BaseView):
    """Vista de inicio de sesión (limpia y refactorizada).

    El método `_setup_view` construye la UI principal. Se han extraído
    pequeñas funciones auxiliares para evitar repetición y mejorar
    legibilidad: carga de iconos y manejo de placeholders.
    """

    def _setup_view(self):
        # --- Paleta de colores y constantes ---
        self.primary = "#2C73D2"
        self.success = "#2E7D32"
        self.white = "#FFFFFF"
        self.light_gray = "#F1F1F1"
        self.text_gray = "#2E2E2E"
        self.danger = "#DC3545"
        self.placeholder_color = "#9aa0a6"
        border_color = "#d0d6db"

        # Contenedor principal que ocupa toda la ventana: dos paneles (izquierda imagen/diseño, derecha formulario)
        container = tk.Frame(self)
        container.grid(row=0, column=0, sticky="nsew")
        try:
            self.grid_rowconfigure(0, weight=1)
            self.grid_columnconfigure(0, weight=1)
        except Exception:
            pass

        # dividir en dos columnas (izquierda imagen grande, derecha formulario)
        left_panel = tk.Frame(container, bg='#1f2326')
        # usar un gris ligeramente distinto para separar visualmente del panel blanco
        right_panel = tk.Frame(container, bg='#ececec')
        left_panel.grid(row=0, column=0, sticky='nsew')
        right_panel.grid(row=0, column=1, sticky='nsew')
        # darle más peso al panel izquierdo (imagen) para replicar el mockup — proporción ~60% / 40%
        container.grid_columnconfigure(0, weight=6)
        container.grid_columnconfigure(1, weight=4)
        container.grid_rowconfigure(0, weight=1)

        # intentar cargar imagen de fondo para el panel izquierdo (si existe en assets/images)
        try:
            img_path_jpg = os.path.join('assets', 'images', 'login_bg.jpg')
            img_path_png = os.path.join('assets', 'images', 'login_bg.png')
            bg_img = None
            if os.path.exists(img_path_jpg):
                bg_img = Image.open(img_path_jpg)
            elif os.path.exists(img_path_png):
                bg_img = Image.open(img_path_png)
            if bg_img:
                # redimensionar dinámicamente según el tamaño del panel izquierdo y aplicar overlay profesional
                def _set_left_bg(event=None):
                    try:
                        w = max(360, left_panel.winfo_width())
                        h = max(360, left_panel.winfo_height())
                        resample_filter = getattr(Image, 'LANCZOS', Image.BICUBIC)
                        img = bg_img.copy().resize((w, h), resample_filter).convert('RGBA')

                        # aplicar overlay oscuro semitransparente para mejorar contraste del texto
                        overlay = Image.new('RGBA', img.size, (0, 0, 0, 110))
                        img = Image.alpha_composite(img, overlay)

                        left_panel._bg_photo = ImageTk.PhotoImage(img)
                        if not hasattr(left_panel, '_bg_label'):
                            left_panel._bg_label = tk.Label(left_panel, image=left_panel._bg_photo, bd=0)
                            left_panel._bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                            # enviar etiqueta de fondo al fondo del panel
                            left_panel._bg_label.lower()
                        else:
                            left_panel._bg_label.config(image=left_panel._bg_photo)
                    except Exception:
                        pass

                left_panel.bind('<Configure>', _set_left_bg)
                try:
                    left_panel.after(50, _set_left_bg)
                except Exception:
                    _set_left_bg()
            else:
                # si no hay imagen, usar un degradado sencillo por fallback (color oscuro)
                try:
                    left_panel.config(bg='#2b2f33')
                except Exception:
                    pass
        except Exception:
            try:
                left_panel.config(bg='#2b2f33')
            except Exception:
                pass

        # Card central en el panel derecho para el formulario
        # Usar un wrapper más sencillo y robusto: un "card" centrado dentro del panel derecho.
        card_wrapper = ttk.Frame(right_panel, style='Card.TFrame')
        card_wrapper.pack_propagate(False)
        # reducir padding exterior para evitar espacios sobrantes
        card_wrapper.pack(fill='both', expand=True, padx=28, pady=28)

        # tarjeta blanca (card) con borde sutil
        card = tk.Frame(card_wrapper, bg=self.white, bd=0, highlightthickness=1, highlightbackground=border_color)
        try:
            card.place(relx=0.5, rely=0.5, anchor='c')
            # ancho ajustado para evitar espacios en blanco innecesarios
            card.config(width=520)
        except Exception:
            card.pack(fill='both', expand=True)

        # contenedor interior con padding para el contenido del formulario
        try:
            inner_content = tk.Frame(card, bg=self.white, bd=0)
            # padding interior más compacto para mejorar densidad visual
            inner_content.pack(fill='both', expand=True, padx=18, pady=16)
            main_frame = inner_content
        except Exception:
            main_frame = card

        # columnas del formulario: 0 = etiquetas (ancho fijo), 1 = campos expandibles
        try:
            # reducir un poco el ancho de la columna de etiquetas para evitar grandes gaps
            main_frame.grid_columnconfigure(0, weight=0, minsize=160)
            main_frame.grid_columnconfigure(1, weight=1)
        except Exception:
            pass

        # a partir de aquí, usar `main_frame` como el contenedor lógico para el layout del formulario

        # Banner: renderizamos el título directamente sobre la imagen
        # Contenido específico del sistema (texto en español, profesional y claro)
        title_text = "Doña Rosa — Sistema de Gestión Comercial"
        subtitle_text = "Acceda a su cuenta para gestionar ventas, inventario y proveedores"
        # reservamos un frame opcional para posibles iconos/decoración (social + texto)
        try:
            # contenedor para el banner (texto grande a la izquierda)
            banner_frame = tk.Frame(left_panel, bg='', padx=24)
            # colocarlo a la izquierda, centrado verticalmente hacia arriba
            banner_frame.place(relx=0.06, rely=0.26, anchor='w')

            # Título grande y subtítulo: usar tk.Label para preservar transparencia
            banner_title = tk.Label(banner_frame, text=title_text, fg=self.white, bg='', font=tkfont.Font(size=24, weight='bold'))
            banner_title.pack(anchor='w')

            banner_sub = tk.Label(banner_frame, text=subtitle_text, fg='#e6e6e6', bg='', wraplength=420, justify='left', font=tkfont.Font(size=11))
            banner_sub.pack(anchor='w', pady=(6, 10))

            # Social icons (pequeños botones/labels)
            social_frame = tk.Frame(left_panel, bg='')
            social_frame.place(relx=0.06, rely=0.92, anchor='sw')
            # intentar cargar iconos comunes; fallback a labels con texto
            for name in ('facebook', 'twitter', 'instagram', 'youtube'):
                try:
                    ico = _load_icon(name, size=18, tint='#ffffff')
                except Exception:
                    ico = None
                if ico:
                    lbl = tk.Label(social_frame, image=ico, bg='', bd=0, cursor='hand2')
                    lbl.image = ico
                else:
                    lbl = tk.Label(social_frame, text=name[0].upper(), bg='#ffffff20', fg=self.white, bd=0, padx=6, pady=4, cursor='hand2')
                lbl.pack(side='left', padx=6)
        except Exception:
            # fallback: no banner si algo falla
            try:
                social_frame = tk.Frame(left_panel, padx=20)
                social_frame.place(relx=0.06, rely=0.86, anchor='sw')
            except Exception:
                pass

        try:
            ttk.Style().theme_use('clam')
        except Exception:
            pass

        # Title eliminado por petición: dejamos placeholder None para compatibilidad
        self._title_label = None
        # subtítulo eliminado; reservar variable para compatibilidad
        self._subtitle_label = None

        # Avatar circular encima del título (estético)
        try:
            # reducir tamaño de avatar para economizar espacio vertical
            avatar_size = 72
            avatar_canvas = tk.Canvas(main_frame, width=avatar_size, height=avatar_size, bg=self.white, highlightthickness=0)
            avatar_canvas.grid(row=0, column=0, columnspan=2, pady=(6, 2))
            # dibujar círculo
            avatar_canvas.create_oval(2, 2, avatar_size-2, avatar_size-2, fill=self.primary, outline='')
            # dibujar ícono de usuario (texto) centrado
            avatar_canvas.create_text(avatar_size/2, avatar_size/2, text='👤', font=tkfont.Font(size=28), fill=self.white)
        except Exception:
            pass

        # --- Helpers internos ---
        def _load_icon(name, size=20, tint=None):
            """Carga `assets/icons/{name}.png`, opcionalmente redimensiona y tiñe al color `tint`.

            Devuelve un `ImageTk.PhotoImage` o `None` en fallo.
            """
            try:
                icons_dir = ensure_icons()
                if not icons_dir:
                    return None
                path = os.path.join(icons_dir, f"{name}.png")
                if not os.path.exists(path):
                    return None

                img = Image.open(path).convert('RGBA')
                if size:
                    resample_filter = getattr(Image, 'LANCZOS', Image.BICUBIC)
                    img = img.resize((size, size), resample_filter)

                if tint:
                    # aplicar tint respetando el canal alpha
                    try:
                        r, g, b = tuple(int(tint.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
                        datas = img.getdata()
                        newdata = []
                        for item in datas:
                            # item -> (r,g,b,a)
                            if item[3] == 0:
                                newdata.append(item)
                            else:
                                newdata.append((r, g, b, item[3]))
                        img.putdata(newdata)
                    except Exception:
                        # si falla el tinting, seguir con la imagen original
                        pass

                return ImageTk.PhotoImage(img)
            except Exception as e:
                logger.debug(f"No se pudo cargar icono: {name} -> {e}")
            return None

        def _apply_placeholder(entry, placeholder, is_password=False, eye_btn=None):
            """Configura comportamiento de placeholder en una Entry."""
            def on_focus_in(_e=None):
                if entry.get() == placeholder:
                    entry.delete(0, tk.END)
                    # restaurar color y fuente normal
                    entry.config(fg=self.text_gray)
                    try:
                        if hasattr(entry, '_normal_font'):
                            entry.config(font=entry._normal_font)
                    except Exception:
                        pass
                    if is_password:
                        entry.config(show='•')
                        if eye_btn:
                            eye_btn.config(state='normal')

            def on_focus_out(_e=None):
                if not entry.get():
                    entry.insert(0, placeholder)
                    # placeholder en gris más tenue y en cursiva
                    entry.config(fg='#a9b0b6')
                    try:
                        if hasattr(entry, '_italic_font'):
                            entry.config(font=entry._italic_font)
                    except Exception:
                        pass
                    if is_password:
                        entry.config(show='')
                        if eye_btn:
                            eye_btn.config(state='disabled')

            entry.bind('<FocusIn>', on_focus_in)
            entry.bind('<FocusOut>', on_focus_out)
            # inicializar placeholder
            entry.insert(0, placeholder)
            entry.config(fg='#a9b0b6')
            try:
                if hasattr(entry, '_italic_font'):
                    entry.config(font=entry._italic_font)
            except Exception:
                pass
            # foco visual consistente para accesibilidad
            def _on_focus_in_border(e=None):
                try:
                    entry.config(highlightthickness=0)
                    # cambiar separador si existe
                    try:
                        parent_frame = entry.master
                        if hasattr(entry, '_sep') and entry._sep:
                            entry._sep.config(bg=self.primary)
                        else:
                            parent_frame.config(highlightthickness=2, highlightbackground=self.primary)
                    except Exception:
                        pass
                except Exception:
                    pass

            def _on_focus_out_border(e=None):
                try:
                    entry.config(highlightthickness=0)
                    try:
                        if hasattr(entry, '_sep') and entry._sep:
                            entry._sep.config(bg=border_color)
                        else:
                            parent_frame = entry.master
                            parent_frame.config(highlightthickness=1, highlightbackground=border_color)
                    except Exception:
                        pass
                except Exception:
                    pass

            entry.bind('<FocusIn>', _on_focus_in_border, add='+')
            entry.bind('<FocusOut>', _on_focus_out_border, add='+')
            if is_password and eye_btn:
                eye_btn.config(state='disabled')

        def _create_field(row, label_text, icon_name=None):
            """Crea y posiciona un label (apilado) encima del input.

            El argumento `row` mantiene compatibilidad con la numeración actual
            usada por la vista: calculamos la fila del label como `2*row-3` y
            colocamos el input justo debajo (label_row+1). Devuelve (label, frame, entry).
            """
            # calcular filas para stacked labels; reservar la fila 0 para el avatar
            # label_row = 1 + (row-1)*2  => 2*row -1
            label_row = 2 * row - 1
            entry_row = label_row + 1

            # contenedor del label (puede contener icono a la izquierda)
            label_container = tk.Frame(main_frame, bg=self.white)
            # reducir márgenes de etiquetas para evitar grandes espacios verticales
            label_container.grid(row=label_row, column=0, columnspan=2, sticky='w', pady=(4, 1), padx=(6, 4))

            icon_img = _load_icon(icon_name, size=18, tint=self.primary) if icon_name else None
            if icon_img:
                icon_out = tk.Label(label_container, image=icon_img, bg=self.white)
                icon_out.image = icon_img
                icon_out.pack(side='left', padx=(0, 8))

            lbl = ttk.Label(label_container, text=label_text, style='Form.TLabel')
            lbl.pack(side='left')

            # Frame que hace de caja blanca alrededor del entry (debajo del label)
            frame = tk.Frame(main_frame, bg=self.white, bd=0, highlightthickness=1, highlightbackground=border_color)
            frame.grid(row=entry_row, column=0, columnspan=2, pady=(0, 8), padx=(4, 8), sticky='ew')
            # columnas internas: 0 = icono (no usado dentro), 1 = entry (expand), 2 = acciones (eye, etc.)
            frame.grid_columnconfigure(0, weight=0)
            frame.grid_columnconfigure(1, weight=1)
            frame.grid_columnconfigure(2, weight=0)

            # Entry principal: resolver fuente desde el tema y crear variantes normal/italic
            try:
                style = ttk.Style()
                entry_font_desc = style.lookup('Form.TLabel', 'font') or None
                if entry_font_desc:
                    entry_font_obj = tkfont.Font(font=entry_font_desc)
                else:
                    entry_font_obj = tkfont.Font(family='Segoe UI', size=12)
            except Exception:
                entry_font_obj = tkfont.Font(family='Segoe UI', size=12)

            # crear variante italic para placeholder
            try:
                italic_font = tkfont.Font(**entry_font_obj.actual())
                italic_font.configure(slant='italic')
            except Exception:
                italic_font = entry_font_obj

            # aumentar altura y usar fondo blanco puro para mejor contraste
            entry = tk.Entry(frame, font=entry_font_obj, bd=0, relief='flat', insertbackground=self.text_gray, bg='#ffffff', fg=self.text_gray,
                             highlightthickness=1, highlightbackground=border_color, highlightcolor=self.primary)
            # ipady ligeramente menor para líneas más compactas
            entry.grid(row=0, column=1, sticky='nsew', padx=(4, 4), pady=6, ipady=6)

            # adjuntar referencias de fuente para que _apply_placeholder las utilice
            try:
                entry._normal_font = entry_font_obj
                entry._italic_font = italic_font
            except Exception:
                pass

            return lbl, frame, entry

        # --- Usuario ---
        user_lbl, user_frame, user_entry = _create_field(1, 'Usuario:', icon_name='user')
        self._user_label = user_lbl
        self._user_frame = user_frame
        self.user_entry = user_entry
        self._user_entry = user_entry
        _apply_placeholder(self.user_entry, 'usuario')
        self.user_entry.bind('<Return>', lambda e: self._login())
        # ESC para limpiar campos
        self.user_entry.bind('<Escape>', lambda e: (self.user_entry.delete(0, tk.END), self.user_entry.insert(0, 'usuario'), self.user_entry.config(fg=self.placeholder_color)))

        # --- Contraseña (con ojo) ---
        pass_lbl, pw_frame, pass_entry = _create_field(2, 'Contraseña:', icon_name='lock')
        self._pass_label = pass_lbl
        self._pw_frame = pw_frame
        self.pass_entry = pass_entry
        self._pass_entry = pass_entry

        # Crear botón ojo
        eye_img = _load_icon('eye')

        if eye_img:
            eye_btn = IconButton(pw_frame, icon='', command=lambda: None, tooltip='Mostrar / ocultar contraseña', size=26)
            try:
                eye_btn.config(image=eye_img)
                eye_btn.image = eye_img
            except Exception:
                eye_btn.set_icon('👁')
        else:
            eye_btn = IconButton(pw_frame, icon='👁', command=lambda: None, tooltip='Mostrar / ocultar contraseña', size=26)

        # Asegurar que el botón ojo tenga apariencia plana y fondo coherente
        try:
            eye_btn.config(relief='flat', bd=0, bg=self.white, highlightthickness=0)
        except Exception:
            pass

        # Columna 2 del frame interno reservada para controles (eye, clear, etc.)
        pw_frame.grid_columnconfigure(2, weight=0)
        # Alinear el botón ojo a la derecha del input y centrar verticalmente
        eye_btn.grid(row=0, column=2, sticky='ns', padx=(6,8), pady=6)

        # Toggle para mostrar/ocultar contraseña; se expone en self
        def _toggle_password_local(_event=None):
            txt = self.pass_entry.get()
            if txt == 'contraseña' or not txt:
                return
            self._password_visible = not getattr(self, '_password_visible', False)
            if self._password_visible:
                self.pass_entry.config(show='')
                try:
                    eye_btn.set_icon('🙈')
                except Exception:
                    try:
                        eye_btn.config(text='🙈')
                    except Exception:
                        pass
            else:
                self.pass_entry.config(show='•')
                try:
                    eye_btn.set_icon('👁')
                except Exception:
                    try:
                        eye_btn.config(text='👁')
                    except Exception:
                        pass

        # asignar el toggle real al botón
        try:
            eye_btn.config(command=_toggle_password_local)
        except Exception:
            pass
        self._toggle_password = _toggle_password_local

        _apply_placeholder(self.pass_entry, 'contraseña', is_password=True, eye_btn=eye_btn)
        self.pass_entry.bind('<Return>', lambda e: self._login())
        self.pass_entry.bind('<Escape>', lambda e: (self.pass_entry.delete(0, tk.END), self.pass_entry.insert(0, 'contraseña'), self.pass_entry.config(fg=self.placeholder_color, show='')))

        def _on_pass_key(_e=None):
            txt = self.pass_entry.get()
            if not txt or txt == 'contraseña':
                eye_btn.config(state='disabled')
                if not getattr(self, '_password_visible', False):
                    self.pass_entry.config(show='')
            else:
                eye_btn.config(state='normal')
                if not getattr(self, '_password_visible', False):
                    self.pass_entry.config(show='•')

        self.pass_entry.bind('<Key>', _on_pass_key)
        self.pass_entry.bind('<KeyRelease>', _on_pass_key)
        try:
            self.pass_entry.bind_all('<Alt-v>', lambda e: _toggle_password_local())
        except Exception:
            pass

        # Accesibilidad: Tab order natural y atajos globales
        try:
            # Enter en cualquier widget enfocado debe intentar login
            self.bind_all('<Control-Return>', lambda e: self._login())
        except Exception:
            pass

        # --- Botones y links ---
        # usar estilo Accent (naranja) para que el botón destaque como en el mockup
        login_btn = CustomButton(main_frame, text="Iniciar Sesión", command=self._login, style='Accent.TButton')
        login_btn.grid(row=5, column=0, columnspan=2, pady=(18, 12), ipadx=6, ipady=8, sticky='ew')
        try:
            login_btn.config(width=30)
        except Exception:
            pass
        self._login_btn = login_btn

        help_label = ttk.Label(main_frame, text="¿Necesita ayuda? Contacte al administrador: admin@donarosa.com", style='Muted.TLabel')
        help_label.grid(row=6, column=0, columnspan=2, pady=(4, 6))

        opts_frame = tk.Frame(main_frame, bg=self.white)
        opts_frame.grid(row=7, column=0, columnspan=2, pady=(6, 6), sticky='ew')
        opts_frame.grid_columnconfigure(0, weight=1)
        opts_frame.grid_columnconfigure(1, weight=0)

        self.remember_var = tk.BooleanVar(value=False)
        try:
            remember_font = ttk.Style().lookup('Form.TLabel', 'font') or ("Segoe UI", 11)
        except Exception:
            remember_font = ("Segoe UI", 11)
        remember_chk = tk.Checkbutton(opts_frame, text="Recordarme", variable=self.remember_var, bg=self.white, font=remember_font)
        remember_chk.grid(row=0, column=0, sticky='w', padx=(2,0))
        self._remember_chk = remember_chk

        try:
            link_font = ttk.Style().lookup('Form.TLabel', 'font') or ("Segoe UI", 11)
        except Exception:
            link_font = ("Segoe UI", 11)

        forgot_label = tk.Label(opts_frame, text="¿Olvidó su contraseña?", fg=self.primary, bg=self.white, cursor="hand2", font=link_font)
        forgot_label.grid(row=0, column=1, sticky='e', padx=(4,8))
        forgot_label.bind('<Button-1>', lambda e: self.show_message("Info", "Contacte al administrador", "info"))
        self._forgot_btn = forgot_label

        version_label = ttk.Label(main_frame, text="v1.0.0", style='Subtitle.TLabel')
        version_label.grid(row=9, column=0, columnspan=2, pady=(14, 6))

        # Información de soporte y copyright — compacto y útil
        contact_label = ttk.Label(main_frame, text="Soporte: soporte@donarosa.com · Tel: (01) 234-5678", style='Muted.TLabel')
        contact_label.grid(row=10, column=0, columnspan=2, pady=(2, 6))

        # mensaje inline
        self.status_label = ttk.Label(main_frame, text="", style='Form.TLabel')
        self.status_label.grid(row=8, column=0, columnspan=2, pady=(8, 0))
        try:
            self.status_label.config(foreground=self.danger)
        except Exception:
            pass

        # Mejorar contraste y padding del estado
        try:
            self.status_label.config(anchor='center')
        except Exception:
            pass

        # guardar widgets clave
        self.widgets = {
            'user_entry': self.user_entry,
            'pass_entry': self.pass_entry,
            'login_btn': login_btn,
            'forgot_btn': getattr(self, '_forgot_btn', None)
        }

        self._main_panel = main_frame

        # Control de intentos de login
        # Máximo 3 intentos; bloqueo temporal tras alcanzarlos
        self._failed_attempts = 0
        self._max_attempts = 3
        # tiempo de bloqueo en segundos (puedes ajustar a 60 si lo prefieres)
        self._lockout_seconds = 30
        self._lockout_remaining = 0
        # --- Feedback visual: shake + resaltar campo con error ---
        def _shake(widget, distance=8, times=6, delay=20):
            """Animación de sacudida que no rompe el layout.

            - Si el widget está administrado por `place`, usa place_configure.
            - Si está administrado por `pack` o `grid`, ajusta temporalmente
              el `padx` para simular la sacudida (no cambia el gestor).
            """
            try:
                manager = widget.winfo_manager()

                # Obtener un valor de padx original para poder restaurarlo
                orig_padx = None
                if manager == 'pack':
                    try:
                        info = widget.pack_info()
                        orig_padx = info.get('padx', 0)
                    except Exception:
                        orig_padx = 0
                elif manager == 'grid':
                    try:
                        info = widget.grid_info()
                        orig_padx = info.get('padx', 0)
                    except Exception:
                        orig_padx = 0

                def _do_shake(count):
                    if count <= 0:
                        # restaurar estado original
                        try:
                            if manager == 'place':
                                widget.place_configure(x=0)
                            elif manager == 'pack':
                                widget.pack_configure(padx=orig_padx)
                            elif manager == 'grid':
                                widget.grid_configure(padx=orig_padx)
                        except Exception:
                            pass
                        return

                    offset = distance if count % 2 == 0 else -distance
                    try:
                        if manager == 'place':
                            widget.place_configure(x=offset)
                        elif manager == 'pack':
                            # ajustar padding horizontal temporalmente
                            try:
                                newpad = (orig_padx + abs(offset)) if isinstance(orig_padx, int) else orig_padx
                                widget.pack_configure(padx=newpad)
                            except Exception:
                                pass
                        elif manager == 'grid':
                            try:
                                newpad = (orig_padx + abs(offset)) if isinstance(orig_padx, int) else orig_padx
                                widget.grid_configure(padx=newpad)
                            except Exception:
                                pass
                    except Exception:
                        pass

                    widget.after(delay, _do_shake, count-1)

                _do_shake(times)
            except Exception:
                pass

        def _mark_field_error(widget, duration=1400):
            try:
                widget.config(highlightthickness=2, highlightbackground=self.danger)
            except Exception:
                try:
                    widget.config(bg=self.danger)
                except Exception:
                    pass

            def _clear():
                try:
                    widget.config(highlightthickness=0, highlightbackground='')
                except Exception:
                    try:
                        widget.config(bg=self.white)
                    except Exception:
                        pass

            try:
                widget.after(duration, _clear)
            except Exception:
                pass

        self._shake = _shake
        self._mark_field_error = _mark_field_error

        # --- Ajuste responsivo ---
        def _resize_panel(event=None):
            try:
                w = container.winfo_width() or self.winfo_width() or 800
                h = container.winfo_height() or self.winfo_height() or 600
                margin = 28
                max_card_width = 720
                available_w = max(360, int(w) - (margin * 2))
                panel_w = min(available_w, max_card_width)
                ideal_h = int(panel_w * 0.62) + 160
                panel_h = max(360, min(int(h * 0.85), ideal_h))
                if panel_w + (margin * 2) > w:
                    panel_w = max(360, w - (margin * 2))
                try:
                    self._main_panel.config(width=panel_w, height=panel_h, padx=16, pady=14)
                except Exception:
                    self._main_panel.config(width=panel_w, height=panel_h)
                try:
                    pad_x = margin
                    self._main_panel.pack_configure(padx=pad_x, pady=max(20, int((h - panel_h) / 4)))
                except Exception:
                    pass

                try:
                    base = max(12, int(panel_w / 36))
                    title_size = max(18, base + 6)
                    subtitle_size = max(11, base + 1)
                    label_size = max(12, base)
                    entry_size = max(12, base)
                    btn_size = max(11, base - 1)
                    try:
                        style = ttk.Style()
                        # intentar obtener familia base desde el estilo Form.TLabel
                        try:
                            base_font_desc = style.lookup('Form.TLabel', 'font')
                            base_font_obj = tkfont.Font(font=base_font_desc) if base_font_desc else tkfont.nametofont('TkDefaultFont')
                        except Exception:
                            base_font_obj = tkfont.nametofont('TkDefaultFont')

                        family = base_font_obj.actual().get('family', 'Segoe UI')

                        title_font = tkfont.Font(family=family, size=title_size, weight='bold')
                        subtitle_font = tkfont.Font(family=family, size=subtitle_size)
                        label_font = tkfont.Font(family=family, size=label_size)
                        entry_font = tkfont.Font(family=family, size=entry_size)
                        btn_font = tkfont.Font(family=family, size=btn_size)

                        if hasattr(self, '_title_label'):
                            self._title_label.config(font=title_font)
                        if hasattr(self, '_subtitle_label'):
                            self._subtitle_label.config(font=subtitle_font)

                        for wgt in [getattr(self, '_user_label', None), getattr(self, '_pass_label', None)]:
                            if wgt:
                                try:
                                    wgt.config(font=label_font)
                                except Exception:
                                    pass
                        for ent in [getattr(self, '_user_entry', None), getattr(self, '_pass_entry', None)]:
                            if ent:
                                try:
                                    ent.config(font=entry_font)
                                except Exception:
                                    pass
                        for b in [getattr(self, '_login_btn', None), getattr(self, '_forgot_btn', None), getattr(self, '_register_btn', None)]:
                            if b:
                                try:
                                    b.config(font=btn_font)
                                except Exception:
                                    pass
                        try:
                            if hasattr(self, '_status_label'):
                                self._status_label.config(font=tkfont.Font(family=family, size=max(9, label_size - 1)))
                        except Exception:
                            pass
                    except Exception:
                        pass
                except Exception:
                    pass
            except Exception:
                pass

        container.bind('<Configure>', _resize_panel)
        try:
            self.after(10, _resize_panel)
        except Exception:
            _resize_panel()
    
    def _login(self):
        """Manejar intento de login"""
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()
        # Limpiar estado previo
        try:
            self.status_label.config(text="")
        except Exception:
            pass

        # Tratar placeholders como valores vacíos
        if username == 'usuario':
            username = ''
        if password == 'contraseña':
            password = ''

        if not username or not password:
            # Mostrar mensaje inline y resaltar campos necesarios
            try:
                self.status_label.config(text="Usuario y contraseña son requeridos", foreground=self.danger)
            except Exception:
                self.show_message("Error", "Usuario y contraseña son requeridos", "error")

            # resaltar campos vacíos
            try:
                if not username:
                    getattr(self, '_mark_field_error', lambda w: None)(getattr(self, '_user_frame', self.user_entry))
                if not password:
                    getattr(self, '_mark_field_error', lambda w: None)(getattr(self, '_pw_frame', self.pass_entry))
                # dar foco al primer campo vacío
                if not username:
                    self.user_entry.focus()
                else:
                    self.pass_entry.focus()
                # efecto shake
                try:
                    getattr(self, '_shake', lambda *a, **k: None)(self._main_panel)
                except Exception:
                    pass
            except Exception:
                pass

            return
        
        try:
            # Deshabilitar botón durante el login
            # indicar inicio y bloquear UI mínima
            try:
                self.widgets['login_btn'].set_text("Iniciando...")
            except Exception:
                pass
            self.widgets['login_btn'].config(state="disabled")
            
            # Intentar login
            try:
                user = AuthService.login(username, password)
            except Exception as e:
                user = None
                logger.error(f"Error llamando a AuthService.login: {e}")
            
            if user:
                logger.info(f"Login exitoso para usuario: {username}")
                # resetear contador de intentos tras éxito
                try:
                    self._failed_attempts = 0
                except Exception:
                    self._failed_attempts = 0
                # Mensaje de bienvenida y navegación al dashboard
                try:
                    # mostrar mensaje inline primero
                    try:
                        self.status_label.config(text=f"Bienvenido {user.nombre}", foreground=self.success)
                    except Exception:
                        pass
                    self.show_message("Bienvenido", f"Bienvenido {user.nombre}", "info")
                except Exception:
                    pass
                from app.router import router
                router.navigate_to('dashboard')
            else:
                # Credenciales inválidas: incrementar contador de fallos
                try:
                    self._failed_attempts = getattr(self, '_failed_attempts', 0) + 1
                except Exception:
                    self._failed_attempts = 1

                # Registrar intento fallido para auditoría
                try:
                    logger.warning(f"Intento de login fallido para usuario='{username}' (intento {self._failed_attempts})")
                except Exception:
                    pass

                attempts_left = max(0, self._max_attempts - self._failed_attempts)

                try:
                    if attempts_left > 0:
                        self.status_label.config(text=f"Credenciales inválidas. Intentos restantes: {attempts_left}", foreground=self.danger)
                    else:
                        # bloquear temporalmente
                        self.status_label.config(text=f"Cuenta bloqueada temporalmente. Intente en {self._lockout_seconds} s.", foreground=self.danger)
                except Exception:
                    # fallback a dialog
                    if attempts_left > 0:
                        self.show_message("Error", f"Credenciales inválidas. Intentos restantes: {attempts_left}", "error")
                    else:
                        self.show_message("Error", "Cuenta bloqueada temporalmente. Intente más tarde.", "error")

                # limpiar campo de contraseña y dar foco
                try:
                    self.pass_entry.delete(0, tk.END)
                    self.pass_entry.focus()
                except Exception:
                    pass

                # feedback visual de error
                try:
                    getattr(self, '_shake', lambda *a, **k: None)(self._main_panel)
                    try:
                        getattr(self, '_mark_field_error', lambda w: None)(getattr(self, '_pw_frame', self.pass_entry))
                    except Exception:
                        pass
                except Exception:
                    pass

                # si se excedieron los intentos, iniciar bloqueo temporal
                try:
                    if self._failed_attempts >= self._max_attempts:
                        # deshabilitar inputs y botón
                        try:
                            self.widgets['login_btn'].config(state='disabled')
                        except Exception:
                            pass
                        try:
                            self.user_entry.config(state='disabled')
                        except Exception:
                            pass
                        try:
                            self.pass_entry.config(state='disabled')
                        except Exception:
                            pass
                        try:
                            self._remember_chk.config(state='disabled')
                        except Exception:
                            pass

                        # iniciar cuenta regresiva
                        try:
                            logger.warning(f"Bloqueo temporal activado para usuario='{username}' tras {self._failed_attempts} intentos")
                        except Exception:
                            pass
                        try:
                            self._lockout_remaining = int(self._lockout_seconds)
                            self._lockout_tick()
                        except Exception:
                            # si falla el tick, simplemente dejar deshabilitado y resetear contador
                            try:
                                logger.error("Fallo iniciando cuenta regresiva de bloqueo")
                            except Exception:
                                pass
                            self._failed_attempts = 0
                except Exception:
                    pass
                
        except Exception as e:
            self.show_message("Error", f"Error al iniciar sesión: {str(e)}", "error")
            logger.error(f"Error en login: {e}")
        
        finally:
            # Rehabilitar botón
            try:
                self.widgets['login_btn'].set_text("Iniciar Sesión")
            except Exception:
                pass
            self.widgets['login_btn'].config(state="normal")
    
    def _lockout_tick(self):
        """Cuenta regresiva para bloqueo temporal de login."""
        try:
            # actualizar mensaje con segundos restantes
            if hasattr(self, 'status_label'):
                try:
                    self.status_label.config(text=f"Cuenta bloqueada. Reintente en {self._lockout_remaining} s.", foreground=self.danger)
                except Exception:
                    pass

            # decrementar
            self._lockout_remaining = max(0, int(getattr(self, '_lockout_remaining', 0)) - 1)

            if self._lockout_remaining <= 0:
                # fin del bloqueo
                self._end_lockout()
            else:
                # llamar de nuevo en 1s
                try:
                    self.after(1000, self._lockout_tick)
                except Exception:
                    # si after no está disponible, intentar usar after de main panel
                    try:
                        self._main_panel.after(1000, self._lockout_tick)
                    except Exception:
                        # no podemos programar el tick; finalizar bloqueo
                        self._end_lockout()
        except Exception:
            # en caso de error, desbloquear para no dejar al usuario atrapado
            try:
                self._end_lockout()
            except Exception:
                pass

    def _end_lockout(self):
        """Restablece el login después del periodo de bloqueo."""
        try:
            self._failed_attempts = 0
        except Exception:
            self._failed_attempts = 0
        try:
            # reactivar campos
            try:
                self.user_entry.config(state='normal')
            except Exception:
                pass
            try:
                self.pass_entry.config(state='normal')
            except Exception:
                pass
            try:
                self._remember_chk.config(state='normal')
            except Exception:
                pass
            try:
                self.widgets['login_btn'].config(state='normal')
            except Exception:
                pass
            try:
                # actualizar texto e indicar que puede intentar
                try:
                    self.status_label.config(text="Puede intentar iniciar sesión nuevamente.", foreground=self.success)
                except Exception:
                    pass
                try:
                    self.widgets['login_btn'].set_text("Iniciar Sesión")
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            pass
    
    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        # Limpiar campos y enfocar en usuario
        try:
            self.user_entry.delete(0, tk.END)
            self.pass_entry.delete(0, tk.END)
            # Reinsertar placeholders para consistencia visual
            self.user_entry.insert(0, 'usuario')
            self.user_entry.config(fg=self.placeholder_color)
            self.pass_entry.insert(0, 'contraseña')
            self.pass_entry.config(fg=self.placeholder_color, show='')
            self.user_entry.focus()
        except Exception:
            try:
                self.user_entry.focus()
            except Exception:
                pass 