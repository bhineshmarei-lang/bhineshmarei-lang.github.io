// 1. SUPABASE CONFIGURATION (Paste your Publishable Key below)
const SUPABASE_URL = 'https://xhnowgihmljpibjvaqkx.supabase.co';
const SUPABASE_ANON_KEY = 'sb_publishable_E8IGERJ2Tmh0dDjfASJTzg_t8CbF5uF';

const isConfigured = SUPABASE_URL.startsWith('http') && SUPABASE_ANON_KEY.length > 20;
const supabaseClient = isConfigured ? window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY) : null;

// 2. 3D WIREFRAME ENGINE (Responsive for Mobile & Desktop)
const container = document.getElementById('three-bg');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
container.appendChild(renderer.domElement);

let material = new THREE.MeshBasicMaterial({ color: '#00f2fe', wireframe: true });
let mesh = new THREE.Mesh(new THREE.TorusKnotGeometry(8, 2.5, 100, 16), material);
scene.add(mesh);
camera.position.z = window.innerWidth < 640 ? 38 : 25;

function animate3D() {
  requestAnimationFrame(animate3D);
  mesh.rotation.x += 0.004;
  mesh.rotation.y += 0.007;
  renderer.render(scene, camera);
}
animate3D();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  camera.position.z = window.innerWidth < 640 ? 38 : 25;
  renderer.setSize(window.innerWidth, window.innerHeight);
});

function update3DScene(color, shape) {
  scene.remove(mesh);
  const geo = shape === 'icosahedron' ? new THREE.IcosahedronGeometry(10, 1) : new THREE.TorusKnotGeometry(8, 2.5, 100, 16);
  material = new THREE.MeshBasicMaterial({ color, wireframe: true });
  mesh = new THREE.Mesh(geo, material);
  scene.add(mesh);
}

// 3. VIEW NAVIGATION & SECRET OWNER ACCESS (#admin or Ctrl+Shift+A)
function showView(view) {
  ['view-home', 'view-admin-login', 'view-admin'].forEach(id => document.getElementById(id).classList.add('hidden'));
  document.getElementById('view-' + view).classList.remove('hidden');
}
if (window.location.hash === '#admin') showView('admin-login');
window.addEventListener('hashchange', () => { if (window.location.hash === '#admin') showView('admin-login'); });
window.addEventListener('keydown', (e) => { if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'a') showView('admin-login'); });

// 4. LOAD EVENTS & GOOGLE FORM BUTTONS
const fallbackEvents = [
  { title: 'Annual Math Olympiad 2026', description: 'Open to all departments. Click below to fill out the Google Form.', category: 'ongoing', event_date: '2026-12-30', form_link: 'https://google.com' },
  { title: 'Topology & AI Symposium', description: 'Guest lecture on geometric deep learning.', category: 'upcoming', event_date: '2027-01-15' },
  { title: 'Pi-Day Exposition 2026', description: 'Archive of our flagship annual exhibition.', category: 'past', event_date: '2026-03-14' }
];

async function loadEventsAndTheme() {
  let events = fallbackEvents;
  if (supabaseClient) {
    const { data: ev } = await supabaseClient.from('events').select('*').order('event_date', { ascending: false });
    if (ev && ev.length > 0) events = ev;
    const { data: cfg } = await supabaseClient.from('site_config').select('*').single();
    if (cfg) update3DScene(cfg.theme_color, cfg['3d_shape']);
  }
  ['ongoing', 'upcoming', 'past'].forEach(cat => {
    const grid = document.getElementById('grid-' + cat);
    const filtered = events.filter(e => e.category === cat);
    grid.innerHTML = filtered.map(ev => `
      <div class="glass-card border border-slate-700 rounded-xl p-4 flex flex-col justify-between">
        <div>
          ${ev.image_url ? `<img src="${ev.image_url}" alt="${ev.title}" class="w-full h-44 object-cover rounded-lg mb-3" />` : ''}
          <h3 class="text-lg sm:text-xl font-semibold text-cyan-300">${ev.title}</h3>
          <p class="text-xs text-slate-400 mb-2">${ev.event_date}</p>
          <p class="text-sm text-slate-300 mb-4">${ev.description || ''}</p>
        </div>
        ${cat === 'ongoing' && ev.form_link ? `<a href="${ev.form_link}" target="_blank" rel="noopener noreferrer" class="block text-center w-full bg-cyan-500 text-black font-bold px-4 py-2.5 rounded-lg text-sm hover:bg-cyan-400 transition">Register on Google Form ↗</a>` : ''}
      </div>
    `).join('');
  });
}

// 5. OWNER EMAIL + PASSWORD LOGIN
async function loginAdminWithPassword(e) {
  e.preventDefault();
  if (!supabaseClient) return;
  const email = document.getElementById('adm-email').value.trim();
  const password = document.getElementById('adm-pass').value;
  const { error } = await supabaseClient.auth.signInWithPassword({ email, password });
  if (!error) {
    document.getElementById('auth-status').textContent = '';
    showView('admin');
  } else {
    document.getElementById('auth-status').textContent = error.message;
  }
}

async function adminLogout() {
  if (supabaseClient) await supabaseClient.auth.signOut();
  history.replaceState(null, '', ' ');
  showView('home');
}

// 6. OWNER UPLOAD EVENT + PHOTO ('Event-Photos' Bucket)
async function handleUploadEvent(e) {
  e.preventDefault();
  let image_url = '';
  const file = document.getElementById('ev-file').files[0];
  if (file) {
    const fileName = `${Date.now()}-${file.name}`;
    const { error } = await supabaseClient.storage.from('Event-Photos').upload(fileName, file);
    if (!error) {
      image_url = supabaseClient.storage.from('Event-Photos').getPublicUrl(fileName).data.publicUrl;
    } else {
      document.getElementById('admin-msg').textContent = 'Photo upload error: ' + error.message;
      return;
    }
  }
  const { error } = await supabaseClient.from('events').insert([{
    title: document.getElementById('ev-title').value,
    description: document.getElementById('ev-desc').value,
    category: document.getElementById('ev-cat').value,
    form_link: document.getElementById('ev-form').value.trim(),
    event_date: document.getElementById('ev-date').value,
    image_url
  }]);
  document.getElementById('admin-msg').textContent = error ? error.message : '✅ Event & Google Form link published!';
  e.target.reset();
  loadEventsAndTheme();
}

async function handleUpdate3DTheme() {
  const theme_color = document.getElementById('cfg-color').value;
  const shape = document.getElementById('cfg-shape').value;
  const { error } = await supabaseClient.from('site_config').update({ theme_color, '3d_shape': shape }).eq('id', 1);
  if (!error) {
    update3DScene(theme_color, shape);
    document.getElementById('admin-msg').textContent = '✅ 3D Theme updated!';
  }
}

// 7. 8-TILE CASUAL PUZZLE
let tiles =;
function renderPuzzle() {
  const grid = document.getElementById('puzzle-grid');
  grid.innerHTML = tiles.map((t, i) => `<button onclick="moveTile(${i})" class="h-16 text-xl font-bold rounded-xl transition ${t === 0 ? 'bg-slate-800/40' : 'bg-purple-600 active:bg-purple-700 hover:bg-purple-500'}">${t || ''}</button>`).join('');
  document.getElementById('puzzle-status').textContent = tiles.join(',') === '1,2,3,4,5,6,7,8,0' ? '🎉 Solved!' : '';
}
function moveTile(i) {
  const empty = tiles.indexOf(0);
  if ([empty - 1, empty + 1, empty - 3, empty + 3].includes(i)) {
    [tiles[empty], tiles[i]] = [tiles[i], tiles[empty]];
    renderPuzzle();
  }
}
function shufflePuzzle() {
  for (let i = 0; i < 40; i++) {
    const empty = tiles.indexOf(0);
    const moves = [empty - 1, empty + 1, empty - 3, empty + 3].filter(m => m >= 0 && m < 9);
    const pick = moves[Math.floor(Math.random() * moves.length)];
    [tiles[empty], tiles[pick]] = [tiles[pick], tiles[empty]];
  }
  renderPuzzle();
}

renderPuzzle();
loadEventsAndTheme();
