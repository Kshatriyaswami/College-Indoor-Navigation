import { MapPin } from "lucide-react";
import locationsData from "@/data/locations.json";

interface LocationSelectorProps {
    value: string | null;
    onChange: (value: string) => void;
}

const LocationSelector = ({ value, onChange }: LocationSelectorProps) => {
    return (
        <div className="space-y-3">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <MapPin className="h-4 w-4" />
                <span>Start Location</span>
            </div>
            <div className="grid grid-cols-1 gap-2">
                {locationsData.startingPoints.map((location) => (
                    <button
                        key={location.id}
                        onClick={() => onChange(location.id)}
                        className={`w-full p-3 rounded-xl border text-left transition-all ${value === location.id
                                ? "border-primary bg-primary/5 shadow-sm"
                                : "border-border hover:border-primary/30"
                            }`}
                    >
                        <div className="font-medium text-sm">{location.name}</div>
                        <div className="text-xs text-muted-foreground">{location.description}</div>
                    </button>
                ))}
            </div>
        </div>
    );
};

export default LocationSelector;
