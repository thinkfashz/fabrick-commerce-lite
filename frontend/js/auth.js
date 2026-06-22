// Punto de extensión para login PocketBase. Mantener liviano en Android.
const auth = { user: null, token: localStorage.getItem('pb_token') || '' };
