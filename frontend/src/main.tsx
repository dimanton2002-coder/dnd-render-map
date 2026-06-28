import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ImageOverlay, MapContainer, Marker, Popup, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './styles.css';
import { api } from './api';
import { Location, User } from './types';

const bounds: L.LatLngBoundsExpression = [[0,0],[900,1400]];
const icon = L.divIcon({ className: 'pin', html: '●', iconSize: [24,24], iconAnchor: [12,12] });

type Draft = Omit<Location,'id'> & { id?: number };
const emptyDraft: Draft = { title: '', type: 'city', x: 700, y: 450, public_description: '', gm_notes: '', is_public: true };

function ClickToAdd({ onClick, enabled }:{onClick:(latlng:L.LatLng)=>void; enabled:boolean}) {
  useMapEvents({ click(e){ if(enabled) onClick(e.latlng); }});
  return null;
}

function App(){
  const [user,setUser]=useState<User|null>(null);
  const [locations,setLocations]=useState<Location[]>([]);
  const [draft,setDraft]=useState<Draft|null>(null);
  const canEdit = user?.role === 'master' || user?.role === 'editor';

  async function load(){
    const u = await api.auth();
    setUser(u);
    setLocations(await api.list());
  }
  useEffect(()=>{ load().catch(console.error); },[]);

  async function save(){
    if(!draft || !draft.title.trim()) return;
    if(draft.id) await api.update(draft.id, draft);
    else await api.create(draft);
    setDraft(null);
    setLocations(await api.list());
  }
  async function remove(id:number){
    if(!confirm('Удалить локацию?')) return;
    await api.remove(id);
    setDraft(null);
    setLocations(await api.list());
  }

  const selected = useMemo(()=> draft?.id ? locations.find(l=>l.id===draft.id) : null,[draft,locations]);

  return <div className="app">
    <aside className="sidebar">
      <h1>Карта мира</h1>
      <p className="muted">Роль: <b>{user?.role || '...'}</b></p>
      {canEdit && <button onClick={()=>setDraft({...emptyDraft})}>+ Новая локация</button>}
      <div className="list">
        {locations.map(l => <button key={l.id} className="place" onClick={()=>setDraft({...l})}>
          <span>{l.title}</span><small>{l.type}{!l.is_public ? ' · скрыто' : ''}</small>
        </button>)}
      </div>
    </aside>
    <main className="map-wrap">
      <MapContainer crs={L.CRS.Simple} bounds={bounds} minZoom={-2} maxZoom={2} className="map">
        <ImageOverlay url="/map.svg" bounds={bounds}/>
        <ClickToAdd enabled={!!draft && canEdit} onClick={(latlng)=>setDraft(d=>d?{...d,x:latlng.lng,y:latlng.lat}:d)} />
        {locations.map(l => <Marker key={l.id} position={[l.y,l.x]} icon={icon} eventHandlers={{click:()=>setDraft({...l})}}>
          <Popup><b>{l.title}</b><br/>{l.type}</Popup>
        </Marker>)}
        {draft && !draft.id && <Marker position={[draft.y,draft.x]} icon={icon}/>} 
      </MapContainer>
    </main>
    <section className="panel">
      {!draft && <div><h2>Выберите пин</h2><p className="muted">Мастер может нажать “Новая локация”, затем кликнуть на карту.</p></div>}
      {draft && <>
        <h2>{draft.id ? 'Локация' : 'Новая локация'}</h2>
        <label>Название<input disabled={!canEdit} value={draft.title} onChange={e=>setDraft({...draft,title:e.target.value})}/></label>
        <label>Тип<select disabled={!canEdit} value={draft.type} onChange={e=>setDraft({...draft,type:e.target.value})}><option value="city">Город</option><option value="village">Деревня</option><option value="dungeon">Подземелье</option><option value="region">Регион</option><option value="other">Другое</option></select></label>
        <label>Описание<textarea disabled={!canEdit} rows={6} value={draft.public_description} onChange={e=>setDraft({...draft,public_description:e.target.value})}/></label>
        {user?.role === 'master' && <label>Заметки мастера<textarea rows={5} value={draft.gm_notes} onChange={e=>setDraft({...draft,gm_notes:e.target.value})}/></label>}
        {canEdit && <label className="check"><input type="checkbox" checked={draft.is_public} onChange={e=>setDraft({...draft,is_public:e.target.checked})}/> Видно игрокам</label>}
        <div className="actions">
          {canEdit && <button onClick={save}>Сохранить</button>}
          {user?.role === 'master' && draft.id && <button className="danger" onClick={()=>remove(draft.id!)}>Удалить</button>}
          <button className="secondary" onClick={()=>setDraft(null)}>Закрыть</button>
        </div>
        {selected && <p className="muted">Координаты: {Math.round(selected.x)}, {Math.round(selected.y)}</p>}
      </>}
    </section>
  </div>
}

createRoot(document.getElementById('root')!).render(<App/>);
