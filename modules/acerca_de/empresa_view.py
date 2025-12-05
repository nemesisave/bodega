import tkinter as tk
from tkinter import ttk
from app.base_view import BaseView
from services.empresa_service import EmpresaService
from core.exceptions import DatabaseError, ValidationError
from core.logger import logger


class EmpresaView(BaseView):
    """Vista de información de la empresa"""
    
    def _setup_view(self):
        """Configurar vista de empresa"""
        self.create_title("🏢 Información de la Empresa", 0, 0, columnspan=2)

        self.summary_title_var = tk.StringVar(value="Configura tu empresa")
        self.summary_subtitle_var = tk.StringVar(value="Registra el RUC y los datos principales para tus reportes.")
        self._card_vars = {
            'ruc': tk.StringVar(value="RUC pendiente"),
            'telefono': tk.StringVar(value="Agrega un teléfono"),
            'email': tk.StringVar(value="Agrega un correo")
        }
        self.status_message_var = tk.StringVar(value="Completa el formulario para activar la ficha corporativa.")

        content = ttk.Frame(self)
        content.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 10))
        content.columnconfigure(0, weight=1)

        self._create_summary_section(content)
        self._create_form_sections(content)
        self._create_highlights_section(content)
        self._create_action_buttons(content)

        self._load_empresa_data()
    
    def _create_summary_section(self, parent):
        summary = ttk.Frame(parent, padding=(20, 18))
        summary.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        summary.columnconfigure(0, weight=1)

        ttk.Label(
            summary,
            textvariable=self.summary_title_var,
            font=("Segoe UI Semibold", 18)
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            summary,
            textvariable=self.summary_subtitle_var,
            style="Normal.TLabel",
            wraplength=820
        ).grid(row=1, column=0, sticky="w", pady=(4, 12))

        cards_frame = ttk.Frame(summary)
        cards_frame.grid(row=2, column=0, sticky="ew")
        for col in range(3):
            cards_frame.columnconfigure(col, weight=1)

        card_data = [
            ("RUC registrado", self._card_vars['ruc']),
            ("Teléfono principal", self._card_vars['telefono']),
            ("Correo corporativo", self._card_vars['email'])
        ]

        for index, (label, var) in enumerate(card_data):
            card = ttk.Frame(cards_frame, padding=14, style="Card.TFrame")
            card.grid(row=0, column=index, sticky="nsew", padx=6, pady=4)
            ttk.Label(card, text=label, style="Normal.TLabel").pack(anchor="w")
            ttk.Label(card, textvariable=var, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(6, 0))

    def _create_form_sections(self, parent):
        form = ttk.Frame(parent)
        form.grid(row=1, column=0, sticky="nsew")
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        identidad_frame = ttk.LabelFrame(form, text="Identidad Corporativa", padding=15)
        identidad_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))
        identidad_frame.columnconfigure(1, weight=1)

        contacto_frame = ttk.LabelFrame(form, text="Contacto y Ubicación", padding=15)
        contacto_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10))
        contacto_frame.columnconfigure(1, weight=1)

        self._build_entry(identidad_frame, "Nombre comercial *", 'nombre_entry', row=0)
        self._build_entry(identidad_frame, "RUC *", 'rut_entry', row=1)

        self._build_entry(contacto_frame, "Dirección", 'direccion_entry', row=0)
        self._build_entry(contacto_frame, "Teléfono", 'telefono_entry', row=1)
        self._build_entry(contacto_frame, "Email", 'email_entry', row=2)

    def _build_entry(self, parent, label, attribute, row):
        ttk.Label(parent, text=f"{label}:", style="Normal.TLabel").grid(row=row, column=0, sticky="w", pady=6, padx=(0, 8))
        entry = ttk.Entry(parent, width=40, font=("Segoe UI", 10))
        entry.grid(row=row, column=1, sticky="ew", pady=6)
        setattr(self, attribute, entry)

    def _create_highlights_section(self, parent):
        insights = ttk.LabelFrame(parent, text="Resumen Operativo", padding=15)
        insights.grid(row=2, column=0, sticky="nsew")
        insights.columnconfigure(0, weight=1)

        ttk.Label(
            insights,
            text="Un vistazo rápido para validar que la información principal esté completa.",
            style="Normal.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.highlights_box = tk.Listbox(
            insights,
            height=4,
            activestyle="none",
            font=("Segoe UI", 10)
        )
        self.highlights_box.grid(row=1, column=0, sticky="nsew", pady=10)

        ttk.Label(
            insights,
            textvariable=self.status_message_var,
            style="Normal.TLabel"
        ).grid(row=2, column=0, sticky="w")

    def _create_action_buttons(self, parent):
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=3, column=0, sticky="e", pady=(12, 0))

        ttk.Button(
            button_frame,
            text="Cancelar",
            command=self._cancelar,
            style="Secondary.TButton"
        ).pack(side="right", padx=6)

        ttk.Button(
            button_frame,
            text="Guardar Cambios",
            command=self._guardar_empresa,
            style="Primary.TButton"
        ).pack(side="right", padx=6)
    
    def _load_empresa_data(self):
        """Cargar datos de la empresa"""
        try:
            empresa = EmpresaService.obtener_empresa()
            self._reset_form()
            self._update_summary(empresa)
            self._update_highlights(empresa)

            if empresa:
                self.nombre_entry.insert(0, empresa.get('nombre', ''))
                self.rut_entry.insert(0, empresa.get('rut', ''))
                self.direccion_entry.insert(0, empresa.get('direccion', ''))
                self.telefono_entry.insert(0, empresa.get('telefono', ''))
                self.email_entry.insert(0, empresa.get('email', ''))
            else:
                self.show_message(
                    "Información",
                    "No se encontró información de la empresa. Complete los datos para crear el registro.",
                    "info"
                )
                
        except Exception as e:
            logger.error(f"Error cargando datos de empresa: {e}")
            self.show_message("Error", "No se pudieron cargar los datos de la empresa", "error")

    def _reset_form(self):
        for entry in [self.nombre_entry, self.rut_entry, self.direccion_entry, self.telefono_entry, self.email_entry]:
            entry.delete(0, tk.END)

    def _update_summary(self, empresa):
        if empresa:
            nombre = empresa.get('nombre') or "Empresa registrada"
            self.summary_title_var.set(nombre)
            direccion = empresa.get('direccion') or "Dirección pendiente"
            telefono = empresa.get('telefono') or "Sin teléfono"
            self.summary_subtitle_var.set(f"{direccion} • Tel. {telefono}")
            self._card_vars['ruc'].set(empresa.get('rut') or "Completa tu RUC")
            self._card_vars['telefono'].set(telefono)
            self._card_vars['email'].set(empresa.get('email') or "Sin correo")
        else:
            self.summary_title_var.set("Configura tu empresa")
            self.summary_subtitle_var.set("Completa los datos para personalizar facturas y reportes.")
            self._card_vars['ruc'].set("RUC pendiente")
            self._card_vars['telefono'].set("Agrega un teléfono")
            self._card_vars['email'].set("Agrega un correo")

    def _update_highlights(self, empresa):
        self.highlights_box.delete(0, tk.END)
        if empresa:
            items = []
            direccion = empresa.get('direccion')
            telefono = empresa.get('telefono')
            email = empresa.get('email')
            items.append(f"Base operativa: {direccion or 'agrega tu dirección fiscal'}")
            items.append(f"Atención principal: {telefono or 'agrega un teléfono de contacto'}")
            items.append(f"Correo institucional: {email or 'agrega un correo oficial'}")
            items.append("Estos datos se sincronizan con reportes y comprobantes.")

            for item in items:
                self.highlights_box.insert(tk.END, f"• {item}")
            self.status_message_var.set("Información corporativa lista para usar.")
        else:
            placeholders = [
                "Ingresa el nombre comercial para mostrarlo en dashboards.",
                "Registra el RUC peruano (11 dígitos).",
                "Añade dirección y teléfonos para órdenes y cotizaciones.",
                "Guarda para activar la ficha corporativa."
            ]
            for item in placeholders:
                self.highlights_box.insert(tk.END, f"• {item}")
            self.status_message_var.set("Aún no hay datos guardados.")
    
    def _guardar_empresa(self):
        """Guardar información de la empresa"""
        try:
            # Obtener datos del formulario
            datos = {
                'nombre': self.nombre_entry.get().strip(),
                'rut': self.rut_entry.get().strip(),
                'direccion': self.direccion_entry.get().strip(),
                'telefono': self.telefono_entry.get().strip(),
                'email': self.email_entry.get().strip()
            }
            
            # Validar campos requeridos
            if not datos['nombre'] or not datos['rut']:
                self.show_message("Error", "Nombre y RUC son campos obligatorios", "error")
                return
            
            # Obtener empresa existente
            empresa_existente = EmpresaService.obtener_empresa()
            
            if empresa_existente:
                # Actualizar empresa existente
                EmpresaService.actualizar_empresa(empresa_existente['id'], **datos)
                self.show_message("Éxito", "Información de la empresa actualizada correctamente", "info")
            else:
                # Crear nueva empresa
                EmpresaService.crear_empresa(**datos)
                self.show_message("Éxito", "Información de la empresa creada correctamente", "info")
                
        except ValidationError as e:
            self.show_message("Error de Validación", str(e), "error")
        except DatabaseError as e:
            logger.error(f"Error guardando empresa: {e}")
            self.show_message("Error", "No se pudo guardar la información de la empresa", "error")
        except Exception as e:
            logger.error(f"Error inesperado guardando empresa: {e}")
            self.show_message("Error", "Ocurrió un error inesperado", "error")
    
    def _cancelar(self):
        """Cancelar y recargar datos originales"""
        self._load_empresa_data()
        self.show_message("Información", "Cambios cancelados", "info")
    
    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        # Verificar permisos de administrador (usar AuthService cuando no hay controller)
        from core.auth import AuthService
        user = AuthService.get_current_user()
        if not user or user.rol != 'admin':
            self.show_message("Acceso Denegado", "Se requieren permisos de administrador", "error")
            from app.router import router
            router.navigate_to('dashboard')