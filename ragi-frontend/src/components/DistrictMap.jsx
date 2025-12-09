import React from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const LOCS = {
  "Bengaluru Urban": [12.9716, 77.5946],
  "Mysuru": [12.2958, 76.6394],
  "Belagavi": [15.8497, 74.4977],
  "Mangaluru": [12.9141, 74.8560],
  "Kalaburagi": [17.3297, 76.8343],
};

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

export default function DistrictMap({ highlight }) {
  const center = [14.5, 75.2];

  return (
    <MapContainer center={center} zoom={6} scrollWheelZoom style={{ height: 400 }}>
      <TileLayer
        attribution="© OpenStreetMap contributors"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {Object.entries(LOCS).map(([name, coords]) => (
        <Marker key={name} position={coords}>
          <Popup>
            <div className="font-medium">{name}</div>
            <div className="text-sm">Click to inspect</div>
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}
