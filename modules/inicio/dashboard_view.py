from tkinter import ttk
from ui.components.table import CustomTable
from ui.components.button import CustomButton
from datetime import datetime, timedelta
from app.base_view import BaseView
from services.venta_service import VentaService
from services.inventario_service import InventarioService
from services.producto_service import ProductoService
from core.utils import utils
from core.logger import logger

class DashboardView(BaseView):
    """Vista del Dashboard Principal"""

    def _setup_view(self):
        """Configurar el dashboard con layout moderno"""
        self.configure(padding=15)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Estados auxiliares para generar insights contextuales
        self._ventas_hoy = []
        self._ventas_ayer_total = 0
        self._productos_bajos = []
        self._category_summary = []

        self._build_header()
        self._build_kpis()
        self._build_tables()
        self._load_dashboard_data()

    def _build_header(self):
        header = ttk.Frame(self, style='Card.TFrame', padding=(20, 15))
        header.grid(row=0, column=0, sticky='ew', pady=(0, 15))
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=1)

        ttk.Label(header, text='📊 Dashboard Principal', style='Title.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(
            header,
            text='Visión instantánea de ventas, inventario y operaciones clave',
            style='Muted.TLabel'
        ).grid(row=1, column=0, sticky='w', pady=(4, 0))

        quick_actions = ttk.Frame(header, style='Card.TFrame')
        quick_actions.grid(row=0, column=1, rowspan=2, sticky='e', padx=(20, 0))
        CustomButton(quick_actions, text='➕ Nueva Venta', command=self._navigate_to_ventas, style='Primary.TButton').pack(side='left', padx=5)
        CustomButton(quick_actions, text='📦 Ver Inventario', command=self._navigate_to_inventario, style='Secondary.TButton').pack(side='left', padx=5)

    def _build_kpis(self):
        kpi_frame = ttk.Frame(self)
        kpi_frame.grid(row=1, column=0, sticky='ew', pady=(0, 15))
        for i in range(4):
            kpi_frame.columnconfigure(i, weight=1, uniform='kpi')
        self._create_kpi_cards(kpi_frame)

    def _build_tables(self):
        content = ttk.Frame(self)
        content.grid(row=2, column=0, sticky='nsew')
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)
        content.rowconfigure(1, weight=0)
        self._create_recent_sales(content)
        self._create_low_stock_products(content)
        self._create_insights_row(content)
    
    def _create_kpi_cards(self, parent):
        """Crear tarjetas de KPIs"""
        self.sales_amount = self._create_kpi(parent, 0, 0, 'Ventas Hoy', '#27ae60', 'Total en ventas')
        
        self.low_stock_count = self._create_kpi(parent, 0, 1, 'Stock Bajo', '#e74c3c', 'Productos por reponer')
        
        self.inventory_value = self._create_kpi(parent, 0, 2, 'Valor Inventario', '#3498db', 'Valor total en stock')
        
        self.monthly_sales = self._create_kpi(parent, 0, 3, 'Ventas Mes', '#9b59b6', 'Total mensual')

    def _create_kpi(self, parent, row, column, title, color, subtitle):
        card = ttk.Frame(parent, style='Card.TFrame', padding=15)
        card.grid(row=row, column=column, sticky='nsew', padx=6, pady=6)
        ttk.Label(card, text=title, style='Subtitle.TLabel').pack(anchor='w')
        value = ttk.Label(card, text='$0', style='Title.TLabel', foreground=color)
        value.pack(anchor='w', pady=(6, 4))
        ttk.Label(card, text=subtitle, style='Muted.TLabel').pack(anchor='w')
        return value
    
    def _create_recent_sales(self, parent):
        """Crear sección de ventas recientes"""
        sales_frame = ttk.Frame(parent, style='Card.TFrame', padding=15)
        sales_frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        sales_frame.columnconfigure(0, weight=1)
        sales_frame.rowconfigure(1, weight=1)
        
        # Toolbar
        toolbar = ttk.Frame(sales_frame)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(toolbar, text='🛒 Ventas Recientes', style='Subtitle.TLabel').pack(side='left')
        CustomButton(toolbar, text="Nueva Venta", command=self._navigate_to_ventas, style="Primary.TButton").pack(side="right")
        CustomButton(toolbar, text="Ver Todas", command=self._view_all_sales, style="Secondary.TButton").pack(side="right", padx=(0, 8))

        # Tabla de ventas usando CustomTable para funcionalidad mejorada
        columns = [
            {'id': 'fecha', 'text': 'Fecha', 'width': 100},
            {'id': 'boleta', 'text': 'Boleta', 'width': 120},
            {'id': 'cliente', 'text': 'Cliente', 'width': 150},
            {'id': 'total', 'text': 'Total', 'width': 100}
        ]

        self.sales_table = CustomTable(sales_frame, columns=columns, height=8, show_toolbar=False)
        # colocar usando grid para mantener consistencia con el frame padre
        self.sales_table.grid(row=1, column=0, sticky="nsew")

        self.sales_empty_label = ttk.Label(
            sales_frame,
            text='Sin ventas recientes. Usa "Nueva Venta" para registrar las primeras del día.',
            style='Muted.TLabel',
            justify='center'
        )
    
    def _create_low_stock_products(self, parent):
        """Crear sección de productos bajos en stock"""
        stock_frame = ttk.Frame(parent, style='Card.TFrame', padding=15)
        stock_frame.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
        stock_frame.columnconfigure(0, weight=1)
        stock_frame.rowconfigure(1, weight=1)
        
        # Toolbar
        toolbar = ttk.Frame(stock_frame)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(toolbar, text='⚠️ Productos por Reponer', style='Subtitle.TLabel').pack(side='left')
        CustomButton(toolbar, text="Ver Inventario", command=self._navigate_to_inventario, style="Primary.TButton").pack(side="right")

        # Tabla de productos bajos en stock (CustomTable)
        columns = [
            {'id': 'producto', 'text': 'Producto', 'width': 150},
            {'id': 'stock', 'text': 'Stock Actual', 'width': 100},
            {'id': 'minimo', 'text': 'Mínimo', 'width': 80},
            {'id': 'estado', 'text': 'Estado', 'width': 100}
        ]

        self.stock_table = CustomTable(stock_frame, columns=columns, height=8, show_toolbar=False)
        self.stock_table.grid(row=1, column=0, sticky="nsew")

        self.stock_empty_label = ttk.Label(
            stock_frame,
            text='Inventario saludable. No hay productos en umbral crítico.',
            style='Muted.TLabel',
            justify='center'
        )

    def _create_insights_row(self, parent):
        insights_frame = ttk.Frame(parent)
        insights_frame.grid(row=1, column=0, columnspan=2, sticky='ew', padx=6, pady=(0, 6))
        insights_frame.columnconfigure(0, weight=2)
        insights_frame.columnconfigure(1, weight=1)
        self._create_category_breakdown(insights_frame)
        self._create_operations_insights(insights_frame)

    def _create_category_breakdown(self, parent):
        category_card = ttk.Frame(parent, style='Card.TFrame', padding=15)
        category_card.grid(row=0, column=0, sticky='nsew', padx=(0, 6))
        ttk.Label(category_card, text='📦 Mezcla por Categoría', style='Subtitle.TLabel').pack(anchor='w')
        ttk.Label(category_card, text='Top de líneas activas con unidades disponibles', style='Muted.TLabel').pack(anchor='w', pady=(2, 8))

        columns = [
            {'id': 'categoria', 'text': 'Categoría', 'width': 160},
            {'id': 'items', 'text': 'Productos', 'width': 90, 'anchor': 'center'},
            {'id': 'stock', 'text': 'Unidades', 'width': 90, 'anchor': 'center'}
        ]

        self.category_table = CustomTable(category_card, columns=columns, height=6, show_toolbar=False)
        self.category_table.pack(fill='both', expand=True)

        self.category_empty_label = ttk.Label(
            category_card,
            text='Aún no registras productos. Usa el nuevo script de semillas para poblar tu catálogo.',
            style='Muted.TLabel',
            justify='center'
        )

    def _create_operations_insights(self, parent):
        insights_card = ttk.Frame(parent, style='Card.TFrame', padding=15)
        insights_card.grid(row=0, column=1, sticky='nsew')
        ttk.Label(insights_card, text='📌 Acciones Sugeridas', style='Subtitle.TLabel').pack(anchor='w')
        ttk.Label(insights_card, text='Ideas rápidas basadas en tus métricas de hoy', style='Muted.TLabel').pack(anchor='w', pady=(2, 10))

        self.insights_container = ttk.Frame(insights_card)
        self.insights_container.pack(fill='both', expand=True)
    
    def _load_dashboard_data(self):
        """Cargar datos del dashboard"""
        try:
            # KPIs principales
            self._load_kpi_data()
            
            # Ventas recientes
            self._load_recent_sales()
            
            # Productos bajos en stock
            self._load_low_stock_products()

            # Resumen de categorías y recomendaciones
            self._load_category_summary()
            self._update_insights_panel()
            
        except Exception as e:
            logger.error(f"Error cargando datos del dashboard: {e}")
            self.show_message("Error", "No se pudieron cargar los datos del dashboard", "error")
    
    def _load_kpi_data(self):
        """Cargar datos de KPIs"""
        try:
            # Ventas de hoy
            hoy = datetime.now().date()
            ventas_hoy = VentaService.obtener_ventas_por_fecha(
                datetime(hoy.year, hoy.month, hoy.day),
                datetime(hoy.year, hoy.month, hoy.day, 23, 59, 59)
            )
            total_hoy = sum(venta.total for venta in ventas_hoy)
            self.sales_amount.config(text=utils.format_currency(total_hoy))
            self._ventas_hoy = ventas_hoy

            # Ventas de ayer para medir tendencia
            ayer = hoy - timedelta(days=1)
            ventas_ayer = VentaService.obtener_ventas_por_fecha(
                datetime(ayer.year, ayer.month, ayer.day),
                datetime(ayer.year, ayer.month, ayer.day, 23, 59, 59)
            )
            self._ventas_ayer_total = sum(venta.total for venta in ventas_ayer)
            
            # Productos bajos en stock
            productos_bajos = ProductoService.obtener_productos_bajo_stock()
            self.low_stock_count.config(text=str(len(productos_bajos)))
            self._productos_bajos = productos_bajos
            
            # Valor del inventario
            kpi_inventario = InventarioService.obtener_kpi_inventario()
            self.inventory_value.config(text=utils.format_currency(kpi_inventario['valor_total']))
            
            # Ventas del mes
            inicio_mes = datetime(hoy.year, hoy.month, 1)
            fin_mes = datetime(hoy.year, hoy.month, hoy.day, 23, 59, 59)
            ventas_mes = VentaService.obtener_ventas_por_fecha(inicio_mes, fin_mes)
            total_mes = sum(venta.total for venta in ventas_mes)
            self.monthly_sales.config(text=utils.format_currency(total_mes))
            
        except Exception as e:
            logger.error(f"Error cargando KPIs: {e}")
    
    def _load_recent_sales(self):
        """Cargar ventas recientes"""
        try:
            # Obtener ventas de los últimos 7 días
            fecha_inicio = datetime.now() - timedelta(days=7)
            ventas = VentaService.obtener_ventas_por_fecha(fecha_inicio, datetime.now())
            
            rows = []
            # Mostrar las 10 más recientes
            for venta in ventas[:10]:
                fecha_str = venta.fecha.strftime("%d/%m %H:%M") if venta.fecha else ""
                cliente = venta.cliente_nombre or "Consumidor Final"
                
                rows.append({
                    'fecha': fecha_str,
                    'boleta': venta.numero_boleta,
                    'cliente': cliente,
                    'total': utils.format_currency(venta.total)
                })

            self.sales_table.load_data(rows)
            self._toggle_empty_overlay(self.sales_empty_label, not rows, relx=0.5, rely=0.55)
                
        except Exception as e:
            logger.error(f"Error cargando ventas recientes: {e}")
    
    def _load_low_stock_products(self):
        """Cargar productos bajos en stock"""
        try:
            productos = ProductoService.obtener_productos_bajo_stock()
            rows = []
            for producto in productos[:10]:  # Mostrar máximo 10
                estado = "CRÍTICO" if producto.stock_actual == 0 else "BAJO"
                rows.append({
                    'producto': producto.nombre,
                    'stock': producto.stock_actual,
                    'minimo': producto.stock_minimo,
                    'estado': estado
                })

            self.stock_table.load_data(rows)
            self._toggle_empty_overlay(self.stock_empty_label, not rows, relx=0.5, rely=0.5)
                
        except Exception as e:
            logger.error(f"Error cargando productos bajos en stock: {e}")

    def _load_category_summary(self):
        """Cargar resumen de productos activos por categoría."""
        try:
            resumen = ProductoService.obtener_resumen_por_categoria(limit=8)
            rows = []
            for item in resumen:
                rows.append({
                    'categoria': item.get('categoria', 'Sin categoría'),
                    'items': item.get('cantidad', 0),
                    'stock': item.get('stock_total', 0)
                })

            self.category_table.load_data(rows)
            self._category_summary = resumen
            self._toggle_empty_overlay(self.category_empty_label, not rows, relx=0.5, rely=0.55)
        except Exception as e:
            logger.error(f"Error cargando resumen de categorías: {e}")
            self.category_table.load_data([])
            self._toggle_empty_overlay(self.category_empty_label, True, relx=0.5, rely=0.55)

    def _update_insights_panel(self):
        """Construir mensajes accionables para el panel lateral."""
        for child in self.insights_container.winfo_children():
            child.destroy()

        messages = []

        total_hoy = sum(venta.total for venta in self._ventas_hoy)
        if total_hoy > 0:
            ticket_promedio = total_hoy / max(len(self._ventas_hoy), 1)
            messages.append(f"Ticket promedio hoy: {utils.format_currency(ticket_promedio)}")
        else:
            messages.append('Registra tu primera venta del día para activar los indicadores.')

        tendencia = total_hoy - self._ventas_ayer_total
        if self._ventas_ayer_total > 0:
            delta = (tendencia / self._ventas_ayer_total) * 100
            signo = '↑' if delta >= 0 else '↓'
            messages.append(f"Tendencia vs. ayer: {signo} {abs(delta):.1f}%")
        elif total_hoy > 0:
            messages.append('¡Primeras ventas del día registradas, mantén el ritmo!')

        if self._productos_bajos:
            criticos = sum(1 for p in self._productos_bajos if p.stock_actual == 0)
            messages.append(f"{len(self._productos_bajos)} productos bajo stock. {criticos} sin unidades disponibles.")
        else:
            messages.append('Inventario estable: no hay productos en umbral crítico.')

        if self._category_summary:
            top = self._category_summary[0]
            messages.append(f"Categoría líder: {top.get('categoria', 'Sin datos')} con {top.get('cantidad', 0)} ítems.")
        else:
            messages.append('Carga las semillas sugeridas para ver el mix de categorías.')

        for msg in messages[:4]:
            row = ttk.Frame(self.insights_container)
            row.pack(fill='x', pady=2)
            ttk.Label(row, text='•', style='Muted.TLabel').pack(side='left', padx=(0, 6))
            ttk.Label(row, text=msg, wraplength=260, justify='left').pack(side='left', fill='x', expand=True)

    def _toggle_empty_overlay(self, widget, visible, relx=0.5, rely=0.5):
        if not widget:
            return
        if visible:
            widget.place(relx=relx, rely=rely, anchor='center')
        else:
            widget.place_forget()
    
    def _navigate_to_ventas(self):
        """Navegar a módulo de ventas"""
        from app.router import router
        router.navigate_to('ventas')
    
    def _navigate_to_inventario(self):
        """Navegar a módulo de inventario"""
        from app.router import router
        router.navigate_to('stock')
    
    def _view_all_sales(self):
        """Ver todas las ventas"""
        from app.router import router
        router.navigate_to('resumen')
    
    def on_show(self):
        """Cuando se muestra la vista"""
        super().on_show()
        self._load_dashboard_data()