import { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { MousePointerClick } from 'lucide-react';
import type { FavoriteLocation } from './FavoritesList';

type MapStyle = 'satellite' | 'streets' | 'dark';

interface WeatherMapProps {
  center: [number, number];
  zoom: number;
  onMapClick: (lat: number, lon: number) => void;
  selectedLocation: { lat: number; lon: number } | null;
  favorites: FavoriteLocation[];
  onSelectFavorite: (fav: FavoriteLocation) => void;
  panelOpen: boolean;
}

export const WeatherMap: React.FC<WeatherMapProps> = ({
  center,
  zoom,
  onMapClick,
  selectedLocation,
  favorites,
  onSelectFavorite,
  panelOpen,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const baseLayersRef = useRef<L.Layer[]>([]);
  const selectedMarkerRef = useRef<L.Marker | null>(null);
  const favMarkersRef = useRef<L.Marker[]>([]);
  const [showToast, setShowToast] = useState(true);
  const [cursorCoords, setCursorCoords] = useState<{ lat: number; lon: number } | null>(null);
  const [mapStyle, setMapStyle] = useState<MapStyle>('satellite');

  // Initialize the map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = L.map(mapContainerRef.current, {
      center: center,
      zoom: zoom,
      minZoom: 2,
      zoomControl: false,
      attributionControl: true,
    });

    // Dedicated labels pane above imagery and overlays
    map.createPane('labels');
    const labelsPane = map.getPane('labels');
    if (labelsPane) {
      labelsPane.style.zIndex = '650';
      labelsPane.style.pointerEvents = 'none';
    }

    // Zoom control positioned at bottom-right
    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // Track mouse position for coordinate display
    map.on('mousemove', (e: L.LeafletMouseEvent) => {
      setCursorCoords({ lat: e.latlng.lat, lon: e.latlng.lng });
    });

    map.on('mouseout', () => {
      setCursorCoords(null);
    });

    mapRef.current = map;

    // Hide toast after 6 seconds
    const toastTimer = setTimeout(() => setShowToast(false), 6000);

    return () => {
      clearTimeout(toastTimer);
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Update map tile layers based on chosen mapStyle
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Remove previous base layers
    baseLayersRef.current.forEach(layer => map.removeLayer(layer));
    baseLayersRef.current = [];

    const newLayers: L.Layer[] = [];

    if (mapStyle === 'satellite') {
      const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: '&copy; Esri, Maxar, Earthstar Geographics',
        maxZoom: 19,
        maxNativeZoom: 17,
        detectRetina: true,
      });
      const labels = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}', {
        attribution: '',
        maxZoom: 19,
        maxNativeZoom: 17,
        pane: 'labels',
        detectRetina: true,
      });
      sat.addTo(map);
      labels.addTo(map);
      newLayers.push(sat, labels);
    } else if (mapStyle === 'streets') {
      const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19,
        detectRetina: true,
      });
      osm.addTo(map);
      newLayers.push(osm);
    } else if (mapStyle === 'dark') {
      const darkBase = L.tileLayer('https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
        attribution: '&copy; Esri, HERE, Garmin',
        maxZoom: 16,
        detectRetina: true,
      });
      const darkLabels = L.tileLayer('https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {
        attribution: '',
        maxZoom: 16,
        pane: 'labels',
        detectRetina: true,
      });
      darkBase.addTo(map);
      darkLabels.addTo(map);
      newLayers.push(darkBase, darkLabels);
    }

    baseLayersRef.current = newLayers;
  }, [mapStyle]);

  // Handle map click
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    const handleClick = (e: L.LeafletMouseEvent) => {
      const { lat, lng } = e.latlng;
      onMapClick(lat, lng);
      setShowToast(false);
    };

    map.on('click', handleClick);
    return () => {
      map.off('click', handleClick);
    };
  }, [onMapClick]);

  // Fly to center when it changes
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    map.flyTo(center, Math.max(map.getZoom(), zoom), {
      duration: 1.5,
      easeLinearity: 0.25,
    });
  }, [center, zoom]);

  // Update selected location marker
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Remove old marker
    if (selectedMarkerRef.current) {
      map.removeLayer(selectedMarkerRef.current);
      selectedMarkerRef.current = null;
    }

    if (selectedLocation) {
      const pulseIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div class="map-marker-pulse"></div>',
        iconSize: [20, 20],
        iconAnchor: [10, 10],
      });

      const marker = L.marker([selectedLocation.lat, selectedLocation.lon], {
        icon: pulseIcon,
        zIndexOffset: 1000,
      }).addTo(map);

      selectedMarkerRef.current = marker;
    }
  }, [selectedLocation]);

  // Update favorite markers
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Remove old favorite markers
    favMarkersRef.current.forEach(m => map.removeLayer(m));
    favMarkersRef.current = [];

    // Add new ones
    favorites.forEach(fav => {
      // Skip if this is the currently selected location
      if (
        selectedLocation &&
        Math.abs(fav.lat - selectedLocation.lat) < 0.01 &&
        Math.abs(fav.lon - selectedLocation.lon) < 0.01
      ) {
        return;
      }

      const favIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div class="fav-map-marker"></div>',
        iconSize: [16, 16],
        iconAnchor: [8, 8],
      });

      const marker = L.marker([fav.lat, fav.lon], {
        icon: favIcon,
        title: fav.name,
      })
        .on('click', (e) => {
          L.DomEvent.stopPropagation(e as any);
          onSelectFavorite(fav);
        })
        .addTo(map);

      favMarkersRef.current.push(marker);
    });
  }, [favorites, selectedLocation, onSelectFavorite]);

  // Invalidate map size when panel opens/closes
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    const timer = setTimeout(() => {
      map.invalidateSize();
    }, 500);
    return () => clearTimeout(timer);
  }, [panelOpen]);

  return (
    <div className="weather-map-container">
      <div ref={mapContainerRef} style={{ width: '100%', height: '100%' }} />

      {/* Map Style Switcher (Satellite, Streets, Dark) */}
      <div className="map-style-switcher">
        <button
          type="button"
          className={`style-pill-btn ${mapStyle === 'satellite' ? 'active' : ''}`}
          onClick={() => setMapStyle('satellite')}
          title="Satellite Imagery"
        >
          Satellite
        </button>
        <button
          type="button"
          className={`style-pill-btn ${mapStyle === 'streets' ? 'active' : ''}`}
          onClick={() => setMapStyle('streets')}
          title="Clear Street & City Atlas Map"
        >
          Streets
        </button>
        <button
          type="button"
          className={`style-pill-btn ${mapStyle === 'dark' ? 'active' : ''}`}
          onClick={() => setMapStyle('dark')}
          title="Minimal Dark Map"
        >
          Dark
        </button>
      </div>

      {/* Instruction toast */}
      {showToast && (
        <div className="map-instruction-toast">
          <MousePointerClick size={20} />
          <span>
            <span className="highlight">Click anywhere</span> on the map to check weather
          </span>
        </div>
      )}

      {/* Coordinates display */}
      {cursorCoords && (
        <div className="coords-display">
          {cursorCoords.lat.toFixed(4)}°, {cursorCoords.lon.toFixed(4)}°
        </div>
      )}
    </div>
  );
};
