const CART_KEY = 'luna_nails_cart';

function getCart() {
  return JSON.parse(localStorage.getItem(CART_KEY) || '[]');
}

function setCart(items) {
  localStorage.setItem(CART_KEY, JSON.stringify(items));
  window.dispatchEvent(new CustomEvent('cart-updated'));
}

function cartCount() {
  return getCart().reduce((sum, item) => sum + Number(item.qty || 1), 0);
}

function normalizeProduct(producto) {
  return {
    id: producto.id,
    nombre: producto.nombre,
    precio: Number(producto.precio || 0),
    categoria: producto.categoria || 'Colección',
    descripcion: producto.descripcion || '',
    badge: producto.badge || 'Premium',
    tono: producto.tono || 'Edición salón',
    imagen: producto.imagen || '',
    stock: Number(producto.stock || 0),
  };
}


function productIncludes(producto) {
  const category = (producto.categoria || '').toLowerCase();
  if (category.includes('servicio') || category.includes('nail art')) {
    return [
      'Evaluación rápida del estado de la uña',
      'Preparación, limpieza y terminación prolija',
      producto.tono || 'Tono o diseño a elección',
      'Resumen listo para coordinar horario por WhatsApp',
    ];
  }
  if (category.includes('pack')) {
    return [
      'Selección preparada para regalo o experiencia compartida',
      'Detalle de valor incluido en el checkout',
      'Confirmación de disponibilidad por WhatsApp',
      'Ideal para campañas, referidos o fechas especiales',
    ];
  }
  return [
    'Producto referencial para cuidado o complemento de manicure',
    producto.tono || 'Tono/terminación de la colección Aura',
    'Stock visible y precio CLP claro',
    'Se puede sumar al carrito junto con servicios',
  ];
}

function productDetailState() {
  return {
    selectedProduct: null,
    detailOpen: false,
    get selectedIncludes() { return this.selectedProduct ? productIncludes(this.selectedProduct) : []; },
    openDetails(producto) { this.selectedProduct = normalizeProduct(producto); this.detailOpen = true; },
    closeDetails() { this.detailOpen = false; },
    addSelectedToCart() { if (!this.selectedProduct) return; this.addToCart(this.selectedProduct); this.closeDetails(); },
  };
}

function addProductToCart(producto) {
  const product = normalizeProduct(producto);
  const items = getCart();
  const current = items.find((item) => item.id === product.id);
  if (current) {
    current.qty = Number(current.qty || 1) + 1;
  } else {
    items.push({ ...product, qty: 1 });
  }
  setCart(items);
  return cartCount();
}

function cartSummary() {
  return {
    drawerOpen: false,
    miniItems: getCart(),
    get count() { return this.miniItems.reduce((sum, item) => sum + Number(item.qty || 1), 0); },
    get miniTotal() { return this.miniItems.reduce((sum, item) => sum + Number(item.precio || 0) * Number(item.qty || 1), 0); },
    refreshCart() { this.miniItems = getCart(); },
    openCart() { this.refreshCart(); this.drawerOpen = true; },
    closeCart() { this.drawerOpen = false; },
    money,
  };
}

function makeWhatsAppMessage(order) {
  const lines = [
    'Hola Aura Nails Studio, quiero confirmar este pedido:',
    '',
    `Nombre: ${order.cliente_nombre}`,
    `WhatsApp: ${order.whatsapp}`,
    `Comuna/Sector: ${order.comuna || 'Por confirmar'}`,
    `Horario ideal: ${order.fecha_reserva || 'Por confirmar'}`,
    `Dirección/retiro: ${order.direccion}`,
    `Entrega: ${order.metodo_entrega}`,
    `Pago: ${order.metodo_pago}`,
    `Notas de diseño: ${order.notas || 'Sin notas adicionales'}`,
    '',
    'Detalle:',
    ...order.items.map((item) => `• ${item.qty} x ${item.nombre} - ${money(Number(item.precio || 0) * Number(item.qty || 1))}`),
    '',
    `Total: ${money(order.total)}`,
  ];
  return lines.join('\n');
}

function storePage() {
  return {
    productos: [],
    destacados: [],
    toast: '',
    loading: true,
    navOpen: false,
    logoOpen: false,
    polishColor: '#d95f8d',
    nailColor: '#f06aa6',
    nailColorAlt: '#c89b5d',
    palette: ['#d95f8d', '#9d315d', '#c89b5d', '#7d5fff', '#25d366', '#ff8fab'],
    ...cartSummary(),
    ...productDetailState(),
    async init() {
      setTimeout(() => { this.loading = false; document.querySelector('.page-loader')?.classList.add('is-hidden'); }, 650);
      try {
        const data = await apiGet('/api/productos');
        this.productos = data.items || [];
        this.destacados = this.productos.slice(0, 3);
      } catch (error) {
        this.toast = 'La colección está tardando. Reintentando al abrir productos.';
        this.productos = [];
        this.destacados = [];
      }
      this.refreshCart();
      window.addEventListener('cart-updated', () => this.refreshCart());
    },
    closeNav() {
      this.navOpen = false;
    },
    togglePolish() {
      this.logoOpen = !this.logoOpen;
      if (this.logoOpen) this.nailColor = this.polishColor;
    },
    cycleNailColor() {
      const next = (this.palette.indexOf(this.nailColor) + 1) % this.palette.length;
      this.nailColor = this.palette[next];
    },
    cycleAltColor() {
      const next = (this.palette.indexOf(this.nailColorAlt) + 1) % this.palette.length;
      this.nailColorAlt = this.palette[next];
    },
    randomizeLook() {
      const pick = () => this.palette[Math.floor(Math.random() * this.palette.length)];
      this.polishColor = pick();
      this.nailColor = pick();
      this.nailColorAlt = pick();
      this.logoOpen = true;
    },
    addToCart(producto) {
      addProductToCart(producto);
      this.refreshCart();
      this.toast = `${producto.nombre} agregado al carrito`;
      setTimeout(() => { this.toast = ''; }, 1800);
    }
  };
}

function productosPage() {
  return {
    navOpen: false,
    productos: [],
    filtro: 'Todos',
    toast: '',
    ...cartSummary(),
    ...productDetailState(),
    async init() {
      try {
        const data = await apiGet('/api/productos');
        this.productos = data.items || [];
      } catch (error) {
        this.toast = 'No se pudo cargar la colección. Revisa conexión local.';
        this.productos = [];
      }
      this.refreshCart();
      window.addEventListener('cart-updated', () => this.refreshCart());
    },
    get categorias() {
      return ['Todos', ...new Set(this.productos.map((p) => p.categoria || 'Colección'))];
    },
    get filtrados() {
      if (this.filtro === 'Todos') return this.productos;
      return this.productos.filter((p) => (p.categoria || 'Colección') === this.filtro);
    },
    closeNav() { this.navOpen = false; },
    addToCart(producto) {
      addProductToCart(producto);
      this.refreshCart();
      this.toast = `${producto.nombre} agregado al carrito`;
      setTimeout(() => { this.toast = ''; }, 1800);
    }
  };
}

function cartPage() {
  return {
    navOpen: false,
    items: [],
    cliente_nombre: '',
    whatsapp: '',
    direccion: '',
    metodo_entrega: 'Retiro en atelier',
    metodo_pago: 'Transferencia bancaria',
    comuna: '',
    fecha_reserva: '',
    notas: '',
    mensaje: '',
    whatsappUrl: '',
    isSubmitting: false,
    init() { this.items = getCart(); },
    closeNav() { this.navOpen = false; },
    money,
    total() { return this.items.reduce((sum, item) => sum + Number(item.precio || 0) * Number(item.qty || 1), 0); },
    subtotal(item) { return Number(item.precio || 0) * Number(item.qty || 1); },
    increment(item) { item.qty = Number(item.qty || 1) + 1; setCart(this.items); },
    decrement(item) {
      item.qty = Math.max(1, Number(item.qty || 1) - 1);
      setCart(this.items);
    },
    remove(item) {
      this.items = this.items.filter((current) => current.id !== item.id);
      setCart(this.items);
    },
    async checkout() {
      this.whatsappUrl = '';
      this.mensaje = '';
      if (!this.items.length) {
        this.mensaje = 'Agrega al menos un producto o servicio antes de crear el pedido.';
        return;
      }
      this.isSubmitting = true;
      const payload = {
        cliente_nombre: this.cliente_nombre,
        cliente_contacto: this.whatsapp,
        whatsapp: this.whatsapp,
        comuna: this.comuna,
        fecha_reserva: this.fecha_reserva,
        direccion: `${this.direccion} · Comuna/Sector: ${this.comuna} · Horario ideal: ${this.fecha_reserva} · Notas: ${this.notas || 'Sin notas'}`,
        metodo_entrega: this.metodo_entrega,
        metodo_pago: this.metodo_pago,
        notas: this.notas,
        items: this.items,
        total: this.total(),
      };
      try {
        const data = await apiPost('/api/ordenes', payload);
        this.whatsappUrl = `https://wa.me/?text=${encodeURIComponent(makeWhatsAppMessage({...payload, direccion: this.direccion}))}`;
        const orderId = data.orden && data.orden.id ? ` #${data.orden.id}` : '';
        this.mensaje = data.modo === 'pocketbase'
          ? `Pedido${orderId} guardado en PocketBase. Ahora envía el resumen por WhatsApp para confirmar entrega y pago.`
          : `Pedido${orderId} guardado en la base local SQLite. Ahora puedes enviarlo por WhatsApp.`;
        setCart([]);
        this.items = [];
      } catch (error) {
        this.mensaje = `No se pudo crear el pedido: ${error.message}`;
      } finally {
        this.isSubmitting = false;
      }
    }
  };
}

function adminPage() {
  return {
    navOpen: false,
    resumen: { ventas_dia: 0, pedidos_dia: 0, productos_activos: 0, stock_bajo: 0, stock_bajo_items: [] },
    productos: [],
    health: null,
    money,
    async init() {
      const [admin, productos, health] = await Promise.all([
        apiGet('/api/admin/resumen'),
        apiGet('/api/productos'),
        apiGet('/api/health'),
      ]);
      this.resumen = admin;
      this.productos = productos.items || [];
      this.health = health;
    },
    closeNav() { this.navOpen = false; }
  };
}
