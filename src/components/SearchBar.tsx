import React, { useState, useEffect, useRef } from 'react';
import { Search, Navigation, X, Loader2, MapPin } from 'lucide-react';
import { searchCities, getCurrentLocation, getCityNameFromCoords } from '../services/locationService';
import type { CitySuggestion } from '../services/locationService';

interface SearchBarProps {
  onSelectCity: (city: { name: string; lat: number; lon: number; country: string }) => void;
}

export const SearchBar: React.FC<SearchBarProps> = ({ onSelectCity }) => {
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState<CitySuggestion[]>([]);
  const [loading, setLoading] = useState(false);
  const [locating, setLocating] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  // Debounced search
  useEffect(() => {
    if (query.trim().length < 2) {
      setSuggestions([]);
      setIsOpen(false);
      return;
    }

    const delayDebounceFn = setTimeout(async () => {
      setLoading(true);
      const results = await searchCities(query);
      setSuggestions(results);
      setIsOpen(results.length > 0);
      setLoading(false);
    }, 400);

    return () => clearTimeout(delayDebounceFn);
  }, [query]);

  // Close suggestions dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSelect = (item: CitySuggestion) => {
    onSelectCity({
      name: item.name,
      lat: item.latitude,
      lon: item.longitude,
      country: item.country,
    });
    setQuery('');
    setSuggestions([]);
    setIsOpen(false);
  };

  const handleClear = () => {
    setQuery('');
    setSuggestions([]);
    setIsOpen(false);
  };

  const handleDetectLocation = async () => {
    setLocating(true);
    try {
      const position = await getCurrentLocation();
      const { latitude, longitude } = position.coords;
      
      // Reverse-geocode to get the city name
      const { city, country } = await getCityNameFromCoords(latitude, longitude);
      
      onSelectCity({
        name: city,
        lat: latitude,
        lon: longitude,
        country: country,
      });
      setQuery('');
      setSuggestions([]);
      setIsOpen(false);
    } catch (error: any) {
      alert(
        error.message ||
        'Unable to detect your location. Please check browser permissions.'
      );
    } finally {
      setLocating(false);
    }
  };

  return (
    <div ref={containerRef} className="search-bar-container">
      <div className="search-input-wrapper">
        <span className="search-icon-left">
          {loading ? <Loader2 className="animate-spin" size={20} /> : <Search size={20} />}
        </span>
        <input
          type="text"
          className="search-input"
          placeholder="Search city or country..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => {
            if (suggestions.length > 0) setIsOpen(true);
          }}
        />
        {query && (
          <button type="button" className="search-clear-btn" onClick={handleClear}>
            <X size={18} />
          </button>
        )}
        <button
          type="button"
          className="detect-location-btn"
          onClick={handleDetectLocation}
          disabled={locating}
          title="Auto-detect Location"
        >
          {locating ? (
            <Loader2 className="animate-spin" size={18} />
          ) : (
            <Navigation size={18} />
          )}
        </button>
      </div>

      {isOpen && suggestions.length > 0 && (
        <ul className="suggestions-dropdown animate-fade-in">
          {suggestions.map((item) => (
            <li
              key={item.id}
              className="suggestion-item"
              onClick={() => handleSelect(item)}
            >
              <MapPin size={16} className="pin-icon" />
              <div className="suggestion-details">
                <span className="suggestion-city">{item.name}</span>
                <span className="suggestion-region">
                  {item.admin1 ? `${item.admin1}, ` : ''}
                  {item.country}
                </span>
              </div>
              <span className="country-code-badge">{item.country_code}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};
