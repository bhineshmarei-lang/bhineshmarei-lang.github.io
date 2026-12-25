import os

files = {
    "package.json": """{
  "name": "continuum-maths-society",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "@supabase/supabase-js": "^2.45.0",
    "next": "^14.2.5",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "three": "^0.167.0"
  },
  "devDependencies": {
    "postcss": "^8.4.40",
    "tailwindcss": "^3.4.7"
  }
}
""",
    "next.config.mjs": """/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          {
            key: 'Content-Security-Policy',
            value: "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.supabase.co; connect-src 'self' https://*.supabase.co; frame-ancestors 'none';",
          },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ];
  },
};

export default nextConfig;
""",
    "tailwind.config.js": """/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};
""",
    "postcss.config.mjs": """/** @type {import('postcss-load-config').Config} */
const config = {
  plugins: {
    tailwindcss: {},
  },
};

export default config;
""",
    "components/ThreeBackground.jsx": """'use client';
import { useEffect, useRef } from 'react';
import * as THREE from 'three';

export default function ThreeBackground({ color = '#00f2fe', shape = 'torusKnot' }) {
  const mountRef = useRef(null);

  useEffect(() => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    
    renderer.setSize(window.innerWidth, window.innerHeight);
    if (mountRef.current) {
      mountRef.current.appendChild(renderer.domElement);
    }

    const geometry = shape === 'icosahedron' 
      ? new THREE.IcosahedronGeometry(10, 1) 
      : new THREE.TorusKnotGeometry(8, 2.5, 100, 16);
      
    const material = new THREE.MeshBasicMaterial({ color, wireframe: true });
    const mesh = new THREE.Mesh(geometry, material);
    scene.add(mesh);
    camera.position.z = 25;

    let animationId;
    const animate = () => {
      animationId = requestAnimationFrame(animate);
      mesh.rotation.x += 0.005;
      mesh.rotation.y += 0.008;
      renderer.render(scene, camera);
    };
    animate();

    const handleResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      cancelAnimationFrame(animationId);
      window.removeEventListener('resize', handleResize);
      if (mountRef.current && renderer.domElement) {
        mountRef.current.removeChild(renderer.domElement);
      }
    };
  }, [color, shape]);

  return <div ref={mountRef} className="fixed inset-0 -z-10 opacity-30 pointer-events-none" />;
}
""",
    "app/globals.css": """@tailwind base;
@tailwind components;
@tailwind utilities;
""",
    "app/layout.jsx": """import './globals.css';

export const metadata = {
  title: 'Continuum Maths Society',
  description: 'Official portal for Continuum Maths Society events, registrations, and games.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="bg-slate-950 text-white antialiased">{children}</body>
    </html>
  );
}
""",
    "app/page.jsx": """'use client';
import { useState, useEffect } from 'react';
import { createClient } from '@supabase/supabase-js';
import ThreeBackground from '../components/ThreeBackground';
import Link from 'next/link';

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL || '',
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || ''
);

export default function Home() {
  const [events, setEvents] = useState([]);
  const [config, setConfig] = useState({ theme_color: '#00f2fe', '3d_shape': 'torusKnot' });
  
  // Casual Non-Math Sliding Puzzle State
  const [tiles, setTiles] = useState([1, 2, 3, 4, 5, 6, 7, 0, 8]);

  useEffect(() => {
    async function loadData() {
      const { data: ev } = await supabase.from('events').select('*').order('event_date', { ascending: false });
      const { data: cfg } = await supabase.from('site_config').select('*').single();
      if (ev) setEvents(ev);
      if (cfg) setConfig(cfg);
    }
    loadData();
  }, []);

  const moveTile = (index) => {
    const emptyIdx = tiles.indexOf(0);
    const validMoves = [emptyIdx - 1, emptyIdx + 1, emptyIdx - 3, emptyIdx + 3];
    if (validMoves.includes(index)) {
      const newTiles = [...tiles];
      [newTiles[emptyIdx], newTiles[index]] = [newTiles[index], newTiles[emptyIdx]];
      setTiles(newTiles);
    }
  };

  const renderSection = (category, heading) => (
    <section className="my-12">
      <h2 className="text-2xl font-bold mb-6 border-b border-cyan-500/40 pb-2">{heading}</h2>
      <div className="grid md:grid-cols-3 gap-6">
        {events.filter(e => e.category === category).map(ev => (
          <div key={ev.id} className="bg-slate-900/80 border border-slate-700 rounded-xl p-4 backdrop-blur">
            {ev.image_url && <img src={ev.image_url} alt={ev.title} className="w-full h-44 object-cover rounded-lg mb-3" />}
            <h3 className="text-xl font-semibold text-cyan-300">{ev.title}</h3>
            <p className="text-xs text-slate-400 mb-2">{ev.event_date}</p>
            <p className="text-sm text-slate-300 mb-4">{ev.description}</p>
            {category === 'ongoing' && (
              <Link href="/auth" className="inline-block bg-cyan-500 text-black font-bold px-4 py-2 rounded-lg text-sm">
                Login to Register
              </Link>
            )}
          </div>
        ))}
        {events.filter(e => e.category === category).length === 0 && (
          <p className="text-slate-400 text-sm">No events listed in this section yet.</p>
        )}
      </div>
    </section>
  );

  return (
    <main className="min-h-screen text-white p-6 max-w-6xl mx-auto">
      <ThreeBackground color={config.theme_color} shape={config['3d_shape']} />
      
      <header className="flex flex-wrap justify-between items-center py-6 border-b border-slate-800 gap-4">
        <h1 className="text-3xl font-extrabold tracking-tight text-cyan-400">Continuum Maths Society</h1>
        <div className="space-x-4">
          <Link href="/auth" className="bg-cyan-500 text-black font-semibold px-4 py-2 rounded-lg hover:bg-cyan-400 transition">
            Student / Admin Login
          </Link>
        </div>
      </header>

      {renderSection('ongoing', '🔥 Ongoing Registrations')}
      {renderSection('upcoming', '📅 Upcoming Events')}
      {renderSection('past', '🏛️ Past Events (This Year Archive)')}

      {/* Casual Games Zone for Non-Math Visitors */}
      <section className="my-12 bg-slate-900/80 border border-purple-500/40 rounded-2xl p-6">
        <h2 className="text-2xl font-bold text-purple-400 mb-2">🎮 Casual Zone: 8-Tile Logic Puzzle</h2>
        <p className="text-sm text-slate-300 mb-4">No formulas needed! Slide the tiles into order from 1 to 8.</p>
        <div className="grid grid-cols-3 gap-2 w-60 mx-auto">
          {tiles.map((tile, idx) => (
            <button
              key={idx}
              onClick={() => moveTile(idx)}
              className={`h-16 text-xl font-bold rounded-lg transition ${tile === 0 ? 'bg-transparent' : 'bg-purple-600 hover:bg-purple-500'}`}
            >
              {tile !== 0 ? tile : ''}
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}
""",
    "app/auth/page.jsx": """'use client';
import { useState } from 'react';
import { createClient } from '@supabase/supabase-js';
import Link from 'next/link';

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL || '',
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || ''
);

export default function AuthPortal() {
  const [mode, setMode] = useState('student'); // 'student' | 'forgot' | 'admin'
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [phone, setPhone] = useState('');
  const [otp, setOtp] = useState('');
  const [status, setStatus] = useState('');

  // Strong Password Regex: Min 8 chars, 1 Uppercase, 1 Lowercase, 1 Number, 1 Special Char
  const isStrongPassword = (pwd) => /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/.test(pwd);

  const handleStudentSignUp = async (e) => {
    e.preventDefault();
    if (!isStrongPassword(password)) {
      return setStatus('Password must have 8+ chars, uppercase, lowercase, number, and symbol (@$!%*?&).');
    }
    const { error } = await supabase.auth.signUp({
      email,
      password,
      options: { data: { full_name: name } }
    });
    setStatus(error ? error.message : 'Account created! Check your email to verify and register for events.');
  };

  const handleForgotPassword = async (e) => {
    e.preventDefault();
    const { error } = await supabase.auth.resetPasswordForEmail(email);
    setStatus(error ? error.message : 'Email OTP / Reset link sent to your inbox!');
  };

  const sendAdminPhoneOTP = async () => {
    const { error } = await supabase.auth.signInWithOtp({ phone });
    setStatus(error ? error.message : 'Personal OTP sent to registered Admin mobile number.');
  };

  const verifyAdminOTP = async () => {
    const { error } = await supabase.auth.verifyOtp({ phone, token: otp, type: 'sms' });
    if (!error) window.location.href = '/admin-dashboard';
    else setStatus(error.message);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white flex flex-col items-center justify-center p-6">
      <Link href="/" className="text-cyan-400 text-sm mb-4 hover:underline">← Back to Continuum Home</Link>
      <div className="bg-slate-900 border border-slate-700 p-8 rounded-2xl max-w-md w-full">
        <div className="flex gap-2 mb-6">
          <button onClick={() => setMode('student')} className={`flex-1 py-2 rounded ${mode === 'student' ? 'bg-cyan-500 text-black font-bold' : 'bg-slate-800'}`}>Student</button>
          <button onClick={() => setMode('forgot')} className={`flex-1 py-2 rounded ${mode === 'forgot' ? 'bg-cyan-500 text-black font-bold' : 'bg-slate-800'}`}>Reset Pwd</button>
          <button onClick={() => setMode('admin')} className={`flex-1 py-2 rounded ${mode === 'admin' ? 'bg-red-500 text-white font-bold' : 'bg-slate-800'}`}>Admin OTP</button>
        </div>

        {mode === 'student' && (
          <form onSubmit={handleStudentSignUp} className="space-y-4">
            <h2 className="text-xl font-bold">Event Registration Access</h2>
            <input type="text" placeholder="Full Name" required onChange={e => setName(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <input type="email" placeholder="Email Address" required onChange={e => setEmail(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <input type="password" placeholder="Strong Password" required onChange={e => setPassword(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <button type="submit" className="w-full bg-cyan-500 text-black font-bold py-3 rounded">Sign Up & Unlock Registration</button>
          </form>
        )}

        {mode === 'forgot' && (
          <form onSubmit={handleForgotPassword} className="space-y-4">
            <h2 className="text-xl font-bold">Recover Password via Email OTP</h2>
            <input type="email" placeholder="Registered Email" required onChange={e => setEmail(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <button type="submit" className="w-full bg-cyan-500 text-black font-bold py-3 rounded">Send Email OTP</button>
          </form>
        )}

        {mode === 'admin' && (
          <div className="space-y-4">
            <h2 className="text-xl font-bold text-red-400">Owner Two-Factor Mobile Login</h2>
            <input type="tel" placeholder="+91 Registered Mobile Number" onChange={e => setPhone(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <button onClick={sendAdminPhoneOTP} className="w-full bg-slate-700 py-2 rounded">Send Personal Mobile OTP</button>
            <input type="text" placeholder="Enter 6-Digit OTP" onChange={e => setOtp(e.target.value)} className="w-full p-3 rounded bg-slate-800" />
            <button onClick={verifyAdminOTP} className="w-full bg-red-600 font-bold py-3 rounded">Verify & Enter Admin Studio</button>
          </div>
        )}

        {status && <p className="mt-4 text-sm text-yellow-400">{status}</p>}
      </div>
    </div>
  );
}
""",
    "app/admin-dashboard/page.jsx": """'use client';
import { useState } from 'react';
import { createClient } from '@supabase/supabase-js';
import Link from 'next/link';

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL || '',
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || ''
);

export default function AdminDashboard() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('upcoming');
  const [eventDate, setEventDate] = useState('');
  const [file, setFile] = useState(null);
  const [themeColor, setThemeColor] = useState('#00f2fe');
  const [shape, setShape] = useState('torusKnot');
  const [msg, setMsg] = useState('');

  const handleUploadEvent = async (e) => {
    e.preventDefault();
    let image_url = '';
    if (file) {
      const fileName = `${Date.now()}-${file.name}`;
      const { error } = await supabase.storage.from('event-photos').upload(fileName, file);
      if (!error) {
        image_url = supabase.storage.from('event-photos').getPublicUrl(fileName).data.publicUrl;
      }
    }

    const { error } = await supabase.from('events').insert([{ title, description, category, event_date: eventDate, image_url }]);
    setMsg(error ? `Access Denied: ${error.message}` : 'Event published safely without altering past records!');
  };

  const handleUpdate3DTheme = async () => {
    const { error } = await supabase.from('site_config').update({ theme_color: themeColor, '3d_shape': shape }).eq('id', 1);
    setMsg(error ? `Access Denied: ${error.message}` : '3D Theme updated across the site!');
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8 max-w-4xl mx-auto space-y-10">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-cyan-400">Continuum Owner Control Panel</h1>
        <Link href="/" className="text-sm text-slate-400 hover:text-white">View Live Site →</Link>
      </div>

      {/* Add New Event Without Changing Past Events */}
      <form onSubmit={handleUploadEvent} className="bg-slate-900 p-6 rounded-xl border border-slate-700 space-y-4">
        <h2 className="text-xl font-bold">Publish New Event & Upload Photo</h2>
        <input type="text" placeholder="Event Name" required onChange={e => setTitle(e.target.value)} className="w-full p-3 bg-slate-800 rounded" />
        <textarea placeholder="Short Event Description" onChange={e => setDescription(e.target.value)} className="w-full p-3 bg-slate-800 rounded" />
        <select onChange={e => setCategory(e.target.value)} className="w-full p-3 bg-slate-800 rounded">
          <option value="ongoing">Ongoing Registration</option>
          <option value="upcoming">Upcoming Event</option>
          <option value="past">Past Events Archive</option>
        </select>
        <input type="date" required onChange={e => setEventDate(e.target.value)} className="w-full p-3 bg-slate-800 rounded" />
        <input type="file" accept="image/*" onChange={e => setFile(e.target.files[0])} className="w-full p-2 bg-slate-800 rounded" />
        <button type="submit" className="bg-cyan-500 text-black font-bold px-6 py-3 rounded">Upload & Publish</button>
      </form>

      {/* Edit 3D Theme */}
      <div className="bg-slate-900 p-6 rounded-xl border border-slate-700 space-y-4">
        <h2 className="text-xl font-bold">Customize 3D Theme (Owner Only)</h2>
        <div className="flex gap-4 items-center">
          <label>3D Wireframe Color:</label>
          <input type="color" value={themeColor} onChange={e => setThemeColor(e.target.value)} />
          <select value={shape} onChange={e => setShape(e.target.value)} className="p-2 bg-slate-800 rounded">
            <option value="torusKnot">Torus Knot (3D)</option>
            <option value="icosahedron">Icosahedron Polyhedron (3D)</option>
          </select>
        </div>
        <button onClick={handleUpdate3DTheme} className="bg-purple-500 text-white font-bold px-6 py-3 rounded">Save 3D Theme</button>
      </div>

      {msg && <p className="text-green-400 font-semibold">{msg}</p>}
    </div>
  );
}
"""
}

base_dir = "continuum-maths-society"
for rel_path, content in files.items():
    full_path = os.path.join(base_dir, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print(f"Created '{base_dir}' with all {len(files)} website files! Drag the contents of '{base_dir}' into GitHub.")
