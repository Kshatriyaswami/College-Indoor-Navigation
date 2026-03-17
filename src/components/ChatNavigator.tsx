import React, { useState, useEffect, useRef } from "react";
import { Bot, User, ChevronRight, Search, Building2, FlaskConical, BookOpen, Briefcase, MapPin, Navigation, UserCheck, ArrowLeft, Volume2, VolumeX, X, Loader2, UserCog } from "lucide-react";
import departmentsData from "@/data/departments.json";
import roomsData from "@/data/rooms.json";
import facultyData from "@/data/faculty.json";
import locationsData from "@/data/locations.json";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { useLanguage } from "@/context/LanguageContext";

interface Message {
    id: string;
    type: "bot" | "user";
    text: string;
    component?: React.ReactNode;
}

interface ChatNavigatorProps {
    onStartNavigation: (destinationId: string, startId: string) => void;
}

const ChatNavigator = ({ onStartNavigation }: ChatNavigatorProps) => {
    const { t, language } = useLanguage();
    const [messages, setMessages] = useState<Message[]>([]);
    const [step, setStep] = useState(0);
    const [isTyping, setIsTyping] = useState(false);
    const [searchQuery, setSearchQuery] = useState("");

    const [selectedDeptId, setSelectedDeptId] = useState<string | null>(null);
    const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
    const [selectedRoomId, setSelectedRoomId] = useState<string | null>(null);
    const [selectedStartId, setSelectedStartId] = useState<string>("node-g-ent-main");

    const scrollRef = useRef<HTMLDivElement>(null);
    const [isSoundEnabled, setIsSoundEnabled] = useState(true);
    const soundEnabledRef = useRef(true);

    // Visitor Log State
    const [showVisitorForm, setShowVisitorForm] = useState(false);
    const [visitorName, setVisitorName] = useState("");
    const [visitorAddress, setVisitorAddress] = useState("");
    const [visitorMobile, setVisitorMobile] = useState("");

    // State for expanded image view
    const [expandedImage, setExpandedImage] = useState<{ url: string; name: string } | null>(null);
    const [isSubmittingVisitor, setIsSubmittingVisitor] = useState(false);

    const scrollToBottom = () => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isTyping]);

    const toggleSound = () => {
        setIsSoundEnabled(prev => {
            soundEnabledRef.current = !prev;
            return !prev;
        });
    };

    const speak = (text: string, onComplete?: () => void) => {
        if (!soundEnabledRef.current || !("speechSynthesis" in window)) {
            onComplete?.();
            return;
        }
        if (window.speechSynthesis.paused) window.speechSynthesis.resume();

        const cleanText = text.replace(/[\u{1F600}-\u{1F6FF}\u{1F300}-\u{1F5FF}\u{1F680}-\u{1F6FF}\u{1F1E0}-\u{1F1FF}\u{2700}-\u{27BF}\u{1F900}-\u{1F9FF}\u{1F018}-\u{1F273}\u{2600}-\u{26FF}\u{1F800}-\u{1F8FF}]/gu, '');

        const play = () => {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(cleanText);
            utterance.rate = 1.4;
            utterance.pitch = 1.0;
            utterance.volume = 1.0;

            const voices = window.speechSynthesis.getVoices();
            // Try to find voice for current language
            let voiceCode = "en";
            if (language === "hi") voiceCode = "hi";
            if (language === "mr") voiceCode = "hi"; // Fallback Marathi to Hindi info if specific mr voice not found, usually Google Hindi handles Devnagari

            const preferredVoice = voices.find(v => v.lang.includes(voiceCode)) ||
                voices.find(v => v.lang.includes("en-US")) ||
                voices[0];

            if (preferredVoice) utterance.voice = preferredVoice;

            // Add event listener for when speech ends
            utterance.onend = () => {
                onComplete?.();
            };

            window.speechSynthesis.speak(utterance);
        };

        if (window.speechSynthesis.getVoices().length === 0) {
            window.speechSynthesis.addEventListener('voiceschanged', play, { once: true });
        } else {
            play();
        }
    };

    const addBotMessage = (text: string, delay = 1000, component?: React.ReactNode, onSpeechComplete?: () => void) => {
        setIsTyping(true);
        setTimeout(() => {
            setIsTyping(false);
            setMessages((prev) => [
                ...prev,
                { id: Math.random().toString(), type: "bot", text, component },
            ]);
            speak(text, onSpeechComplete);
        }, delay);
    };

    const addUserMessage = (text: string) => {
        setMessages((prev) => [
            ...prev,
            { id: Math.random().toString(), type: "user", text },
        ]);
    };

    useEffect(() => {
        addBotMessage(t("welcome"));
        setStep(1);
    }, []);

    useEffect(() => {
        if (step === 1 && messages.length === 1) {
            setTimeout(() => {
                addBotMessage(t("select_dept"));
            }, 1000);
        }
    }, [step, messages]);

    // Global Search Logic
    const handleGlobalSearch = (query: string) => {
        const q = query.toLowerCase().trim();
        if (!q) return [];

        // 1. Check Amenities/Utilities (Toilets, Water, Store) -- Force "Common"
        if (q.includes("toilet") || q.includes("washroom") || q.includes("restroom") || q.includes("bathroom")) {
            return roomsData.rooms
                .filter(r => r.type === "amenity" && (r.name.toLowerCase().includes("toilet") || r.id.includes("toilet")))
                .map(r => ({ ...r, sub: `${t("floor_info_" + r.floor)}`, matchType: "amenity" }));
        }
        if (q.includes("library")) {
            return roomsData.rooms.filter(r => r.id === "room-library").map(r => ({ ...r, sub: "Ground Floor", matchType: "amenity" }));
        }

        // 2. Search Rooms Global
        const roomMatches = roomsData.rooms.filter(r =>
            r.room_number.toLowerCase().includes(q) ||
            r.name.toLowerCase().includes(q)
        ).map(r => ({ ...r, sub: `${r.room_number} • ${r.department_id}`, matchType: "room" }));

        // 3. Search Faculty Global
        const facultyMatches = facultyData.faculty.filter(f =>
            f.name.toLowerCase().includes(q) ||
            f.designation.toLowerCase().includes(q)
        ).map(f => ({
            id: f.location_id,
            name: `${f.name} (${f.designation})`,
            sub: f.department,
            matchType: "faculty",
            original_id: f.id,
            image: f.image // pass image for preview
        })).filter(f => f.id && f.id !== "unknown"); // Filter out unknown locations

        return [...roomMatches, ...facultyMatches].slice(0, 5); // Limit 5
    };


    const handleDeptSelect = (deptId: string, deptName: string) => {
        setSelectedDeptId(deptId);
        addUserMessage(deptName);
        setStep(2);
        addBotMessage(t("select_cat"));
    };

    const handleCategorySelect = (categoryId: string, categoryLabel: string) => {
        setSelectedCategory(categoryId);
        addUserMessage(categoryLabel);
        setStep(3);
        addBotMessage(t("please_search"));
    };

    const handleRoomSelect = (roomId: string, roomName: string, forceShowStaffId?: string) => {
        setSelectedRoomId(roomId);
        addUserMessage(roomName);

        // Find staff in this room
        let staffInRoom = facultyData.faculty.filter(f => f.location_id === roomId);

        // If a specific staff member was clicked, show ONLY them if we want to "simplify"
        if (forceShowStaffId) {
            const forcedStaff = facultyData.faculty.find(f => f.id === forceShowStaffId);
            if (forcedStaff) {
                // Show ONLY the selected staff member to avoid grid clutter
                staffInRoom = [forcedStaff];
            }
        }

        if (staffInRoom.length > 0) {
            // If strictly "single at a time", maybe we should always just show the first one if length > 0?
            // But for a room (e.g. "Staff Room"), showing all IS useful.
            // The user complaint was likely about clicking a PERSON and seeing a GRID of everyone including HOD.
            // So limiting to [forcedStaff] resolves that specific flow.

            // If it's a room click (no forced Id) and there are many, we still show grid? 
            // The user said "dont show that whole grid".
            // I'll stick to the forcedStaff logic for now as it directly addresses "selecting the staff".

            const staffDisplay = (
                <div className="flex justify-center mt-2">
                    {staffInRoom.map((f: any) => (
                        <div key={f.id} className="bg-background/50 p-4 rounded-xl border border-border flex flex-col items-center text-center w-48">
                            <div
                                onClick={() => f.image && setExpandedImage({ url: f.image, name: f.name })}
                                className="w-32 h-32 rounded-full overflow-hidden bg-muted mb-3 border-4 border-primary/20 shadow-sm relative hover:scale-105 transition-transform cursor-pointer"
                            >
                                {f.image ? (
                                    <img src={f.image} alt={f.name} className="w-full h-full object-cover" />
                                ) : (
                                    <User className="w-full h-full p-6 text-muted-foreground" />
                                )}
                            </div>
                            <div className="text-base font-bold text-foreground leading-tight px-2">{f.name}</div>
                            <div className="text-xs text-muted-foreground mt-1 font-medium">{f.designation}</div>
                        </div>
                    ))}
                </div>
            );

            // If we have multiple staff (e.g. room click) and user really hates grid, we might need a carousel?
            // But let's assume the "Single at a time" applied to the result of clicking a person.
            // AND I will change the container to `flex justify-center` instead of grid if there is only 1 item, to look better.
            // Actually, if there are multiple (Room click), I'll keep the grid but if there's 1 (Person click), it's centered.

            const isSingle = staffInRoom.length === 1;

            const finalDisplay = isSingle ? (
                <div className="flex justify-center mt-2">
                    {staffInRoom.map((f: any) => (
                        <div key={f.id} className="bg-background/50 p-4 rounded-xl border border-border flex flex-col items-center text-center w-56 animate-in zoom-in-95">
                            <div
                                onClick={() => f.image && setExpandedImage({ url: f.image, name: f.name })}
                                className="w-32 h-32 rounded-full overflow-hidden bg-muted mb-3 border-4 border-primary/20 shadow-sm relative hover:scale-105 transition-transform cursor-pointer"
                            >
                                {f.image ? (
                                    <img src={f.image} alt={f.name} className="w-full h-full object-cover" />
                                ) : (
                                    <User className="w-full h-full p-6 text-muted-foreground" />
                                )}
                            </div>
                            <div className="text-base font-bold text-foreground leading-tight">{f.name}</div>
                            <div className="text-xs text-muted-foreground mt-1 font-medium">{f.designation}</div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="grid grid-cols-2 gap-3 mt-2">
                    {staffInRoom.map((f: any) => (
                        <div key={f.id} className="bg-background/50 p-3 rounded-xl border border-border flex flex-col items-center text-center">
                            <div
                                onClick={() => f.image && setExpandedImage({ url: f.image, name: f.name })}
                                className="w-24 h-24 rounded-full overflow-hidden bg-muted mb-2 border-2 border-primary/20 shadow-sm relative hover:scale-105 transition-transform cursor-pointer"
                            >
                                {f.image ? (
                                    <img src={f.image} alt={f.name} className="w-full h-full object-cover" />
                                ) : (
                                    <User className="w-full h-full p-4 text-muted-foreground" />
                                )}
                            </div>
                            <div className="text-sm font-bold text-foreground leading-tight">{f.name}</div>
                            <div className="text-xs text-muted-foreground mt-1">{f.designation}</div>
                        </div>
                    ))}
                </div>
            );

            addBotMessage(
                t("found_room"),
                1000,
                finalDisplay,
                () => {
                    setTimeout(() => {
                        addBotMessage(t("where_start"));
                    }, 500);
                }
            );
            setStep(4);
        } else {
            setStep(4);
            addBotMessage(t("where_start"));
        }
    };

    const handleStartSelect = (id: string, name: string) => {
        setSelectedStartId(id);
        addUserMessage(name);
        setStep(5);
        addBotMessage(t("mapped_route"));
    };

    const handleMapClick = (elementId: string) => {
        const room = roomsData.rooms.find(r => r.id === elementId || r.svg_id === elementId);
        if (room) {
            // If clicked on map, we treat it as selecting a room for info/nav
            handleRoomSelect(room.id, room.name);
        }
    };

    const handleBack = () => {
        if (step > 1) {
            setStep((prev) => prev - 1);
            if (step === 2) {
                setSelectedDeptId(null);
            } else if (step === 3) {
                setSelectedCategory(null);
            } else if (step === 4) {
                setSelectedRoomId(null);
                setSearchQuery("");
            } else if (step === 5) {
                // Changing start point
            }
        }
    };

    const handleStartClick = () => {
        // Ask for visitor info from all starting points
        const allStartingPointIds = locationsData.startingPoints.map(sp => sp.id);
        if (allStartingPointIds.includes(selectedStartId)) {
            setShowVisitorForm(true);
        } else {
            onStartNavigation(selectedRoomId!, selectedStartId);
        }
    };

    const handleVisitorSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmittingVisitor(true);

        // Simple validation
        if (!visitorName.trim()) {
            setIsSubmittingVisitor(false);
            return;
        }

        // Get entry point name from locations data
        const selectedLocation = locationsData.startingPoints.find(l => l.id === selectedStartId);
        const entryPointName = selectedLocation?.name || "Unknown Entrance";

        try {
            await fetch('/api/visitor-log', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: visitorName,
                    address: visitorAddress,
                    mobile: visitorMobile,
                    entry_point: entryPointName,
                })
            });
        } catch (err) {
            console.error("Visitor logging failed:", err);
            // Proceed anyway
        } finally {
            setIsSubmittingVisitor(false);
            setShowVisitorForm(false);
            // Clear form fields
            setVisitorName("");
            setVisitorAddress("");
            setVisitorMobile("");
            // Proceed to navigation
            onStartNavigation(selectedRoomId!, selectedStartId);
        }
    };



    const allCategories = [
        { id: "classroom", label: t("room"), icon: <BookOpen className="h-4 w-4" /> },
        { id: "lab", label: t("lab"), icon: <FlaskConical className="h-4 w-4" /> },
        { id: "office", label: t("office"), icon: <Briefcase className="h-4 w-4" /> },
        { id: "faculty", label: t("faculty"), icon: <UserCheck className="h-4 w-4" /> },
        { id: "non_teaching", label: t("non_teaching"), icon: <UserCog className="h-4 w-4" /> },
    ];

    const categories = allCategories.filter(cat => {
        if (selectedDeptId === "admin-office") {
            return cat.id === "office" || cat.id === "faculty" || cat.id === "non_teaching";
        }
        // if (selectedDeptId === "sci-hum" && cat.id === "office") {
        //     return false;
        // }
        return true;
    });

    const FLOOR_INFO: Record<string, string> = {
        "basement": t("floor_info_basement"),
        "ground": t("floor_info_ground"),
        "first": t("floor_info_first"),
        "second": t("floor_info_second"),
        "third": t("floor_info_third")
    };

    const getSearchResults = () => {
        if (!selectedCategory || !selectedDeptId) return [];

        const query = searchQuery.toLowerCase().trim();
        const isHODSearch = query === "hod" || query === "head of department" || query === "office";

        const floorMatch = Object.keys(FLOOR_INFO).find(f => query.includes(f));
        if (floorMatch) {
            return [{
                id: `info-${floorMatch}`,
                name: `${floorMatch.charAt(0).toUpperCase() + floorMatch.slice(1)} ${t("floor_guide")}`,
                sub: FLOOR_INFO[floorMatch],
                type: 'info',
                priority: 3
            }];
        }

        const roomMatch = roomsData.rooms.find(r =>
            r.room_number.toLowerCase() === query && r.department_id === selectedDeptId
        );
        if (roomMatch) {
            return [{
                id: roomMatch.id,
                name: roomMatch.name,
                sub: `Room ${roomMatch.room_number} • ${roomMatch.floor} floor`,
                type: roomMatch.type,
                priority: 2
            }];
        }

        const facultyResults = (selectedCategory === 'faculty' || selectedCategory === 'non_teaching') ? facultyData.faculty
            .filter(f => {
                const deptMatch = (f.department.toLowerCase().includes("computer") && selectedDeptId === "computer-eng") ||
                    (f.department.toLowerCase().includes("mechanical") && selectedDeptId === "mech-eng") ||
                    (f.department.toLowerCase().includes("electronic") && selectedDeptId === "entc-eng") ||
                    (f.department.toLowerCase().includes("civil") && selectedDeptId === "civil-eng") ||
                    (f.department.toLowerCase().includes("science") && selectedDeptId === "sci-hum") ||
                    (f.department.toLowerCase().includes("administration") && selectedDeptId === "admin-office") ||
                    (selectedDeptId === "common");
                return deptMatch;
            })
            .filter(f => {
                const isNonTeaching = f.staff_type === 'SUPPORT_STAFF' || f.staff_type === 'TECHNICIAN' || f.staff_type === 'CLERK' || f.designation.toLowerCase().includes('peon');
                if (selectedCategory === 'non_teaching' && !isNonTeaching) return false;
                if (selectedCategory === 'faculty' && isNonTeaching) return false;

                return (
                    f.name.toLowerCase().includes(query) ||
                    f.designation.toLowerCase().includes(query) ||
                    f.room_number.toLowerCase().includes(query) ||
                    (isHODSearch && f.designation.toLowerCase().includes("hod"))
                );
            })
            .map(f => {
                let finalId = f.location_id;
                let subText = `Room ${f.room_number}`;
                let isRedirect = false;

                // Redirect Logic for Unassigned Staff
                if (f.location_id === "unknown" || !f.location_id) {
                    if (f.staff_type === "SUPPORT_STAFF" || f.staff_type === "TECHNICIAN" || f.designation.toLowerCase().includes("peon")) {
                        subText = f.department; // Just show department name
                        // Keep finalId as unknown or null, so it doesn't navigate to HOD
                    } else {
                        const deptHOD = facultyData.faculty.find(h =>
                            h.staff_type === "HOD" && h.department === f.department
                        );
                        if (deptHOD && deptHOD.location_id && deptHOD.location_id !== "unknown") {
                            finalId = deptHOD.location_id;
                            subText = `Located at HOD Cabin (Room ${deptHOD.room_number})`;
                            isRedirect = true;
                        }
                    }
                }

                return {
                    id: finalId,
                    name: `${f.name} (${f.designation})`,
                    sub: subText,
                    type: 'faculty',
                    priority: (isHODSearch && f.designation.toLowerCase().includes("hod")) ? 1 : 0,
                    original_id: f.id // Keep track of faculty ID
                };
            }) : [];

        const roomResults = roomsData.rooms
            .filter(loc => {
                const deptMatch = loc.department_id === selectedDeptId || selectedDeptId === 'common';
                const typeMatch = loc.type === selectedCategory;
                const isCommonOverride = selectedDeptId === 'common' && (loc.department_id === 'common' || loc.type === 'amenity');
                if (selectedDeptId === 'common') return isCommonOverride;
                return deptMatch && typeMatch;
            })
            .filter(loc =>
                loc.name.toLowerCase().includes(query) ||
                loc.room_number.toLowerCase().includes(query) ||
                (isHODSearch && loc.name.toLowerCase().includes("hod"))
            )
            .map(loc => ({
                id: loc.id,
                name: loc.name,
                sub: `Room ${loc.room_number} • ${loc.floor} floor`,
                type: loc.type,
                priority: (isHODSearch && loc.name.toLowerCase().includes("hod")) ? 1 : 0,
                original_id: undefined // Explicitly add undefined
            }));

        const combined = [...facultyResults, ...roomResults];
        const uniqueItems = combined.filter((item, index, self) =>
            index === self.findIndex((t) => (
                t.id === item.id && t.name === item.name
            ))
        );

        return uniqueItems.sort((a, b) => {
            if (b.priority !== a.priority) return (b.priority || 0) - (a.priority || 0);
            return a.name.localeCompare(b.name);
        });
    };

    const searchResults = getSearchResults();

    return (
        <div className="flex flex-col h-full w-full bg-transparent overflow-hidden relative transition-all duration-300">
            <button
                onClick={toggleSound}
                className="absolute top-0 right-4 lg:right-6 lg:top-0 z-10 p-2 rounded-full bg-background/50 backdrop-blur-md shadow-md border border-border/50 hover:bg-muted/80 transition-all text-primary"
                title={isSoundEnabled ? t("voice_enabled") : t("voice_disabled")}
            >
                {isSoundEnabled ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
            </button>
            {/* Chat Area */}
            <div
                ref={scrollRef}
                className="flex-1 overflow-y-auto p-4 lg:px-6 space-y-4 scroll-smooth custom-scrollbar mt-8 lg:mt-0"
            >
                {messages.map((msg) => (
                    <div
                        key={msg.id}
                        className={`flex ${msg.type === "user" ? "justify-end" : "justify-start"} animate-in fade-in slide-in-from-bottom-2 duration-300`}
                    >
                        <div
                            className={`max-w-[85%] lg:max-w-[80%] p-4 rounded-2xl shadow-sm ${msg.type === "user"
                                ? "bg-primary text-primary-foreground rounded-tr-none shadow-primary/20"
                                : "bg-card border border-border/50 rounded-tl-none shadow-sm"
                                }`}
                        >
                            <div className="flex items-center gap-2 mb-1">
                                {msg.type === "bot" ? (
                                    <Bot className="h-3 w-3 text-primary" />
                                ) : (
                                    <User className="h-3 w-3 text-primary-foreground/70" />
                                )}
                                <span className="text-[10px] uppercase tracking-wider font-bold opacity-70">
                                    {msg.type === "bot" ? "Pathfinder" : "You"}
                                </span>
                            </div>
                            <p className="text-sm lg:text-base leading-relaxed font-sans">{msg.text}</p>
                            {msg.component && <div className="mt-3 w-full animate-in fade-in zoom-in-95 duration-500">{msg.component}</div>}
                        </div>
                    </div>
                ))}

                {isTyping && (
                    <div className="flex justify-start animate-in fade-in duration-300">
                        <div className="bg-card/80 border border-border/50 p-4 rounded-2xl rounded-tl-none flex gap-1">
                            <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce"></span>
                            <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce [animation-delay:0.2s]"></span>
                            <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce [animation-delay:0.4s]"></span>
                        </div>
                    </div>
                )}
            </div>

            {/* Input Area */}
            <div className="p-4 lg:p-6 bg-card/40 backdrop-blur-md border-t border-border/50 flex flex-col max-h-[80vh]">
                {step > 1 && !isTyping && (
                    <button
                        onClick={handleBack}
                        className="mb-3 px-2 py-1 -ml-2 rounded-md hover:bg-muted/50 text-xs lg:text-sm font-medium text-muted-foreground hover:text-primary transition-all flex items-center gap-1.5 w-fit shrink-0"
                    >
                        <ArrowLeft className="h-3.5 w-3.5" />
                        {t("back_prev")}
                    </button>
                )}

                {step === 1 && !isTyping && (
                    <div className="space-y-4 animate-in zoom-in-95 duration-300 flex-1 min-h-0 flex flex-col">
                        {/* Global Search Input */}
                        <div className="relative shrink-0 flex items-center gap-2">
                            <div className="relative flex-1">
                                <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                                <input
                                    type="text"
                                    placeholder={t("search_placeholder") || "Search rooms, faculty, amenities..."}
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    className="w-full pl-10 pr-4 py-3 rounded-xl border-2 border-border bg-background/50 backdrop-blur-sm focus:border-primary outline-none transition-all text-sm lg:text-base shadow-sm focus:shadow-md"
                                    autoFocus
                                />
                            </div>
                            {searchQuery && (
                                <button
                                    onClick={() => setSearchQuery("")}
                                    className="p-3.5 rounded-xl bg-muted/50 border border-border/50 text-muted-foreground hover:bg-destructive/10 hover:text-destructive hover:border-destructive/20 transition-colors"
                                    title="Close Search"
                                >
                                    <X className="h-5 w-5" />
                                </button>
                            )}
                        </div>

                        {/* Quick Chips (Only if no search) */}
                        {!searchQuery && (
                            <div className="flex gap-2 overflow-x-auto pb-2 shrink-0 scrollbar-hide">
                                <button onClick={() => setSearchQuery("toilet")} className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-xs font-medium text-primary hover:bg-primary/20 transition-colors whitespace-nowrap">
                                    <div className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" />
                                    Washroom
                                </button>
                                <button onClick={() => setSearchQuery("library")} className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-xs font-medium text-primary hover:bg-primary/20 transition-colors whitespace-nowrap">
                                    <BookOpen className="w-3 h-3" />
                                    Library
                                </button>
                                <button onClick={() => setSearchQuery("Principal")} className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-xs font-medium text-primary hover:bg-primary/20 transition-colors whitespace-nowrap">
                                    <UserCheck className="w-3 h-3" />
                                    Principal
                                </button>
                            </div>
                        )}

                        {/* Content Area: Search Results OR Departments */}
                        <div className="overflow-y-auto pr-1 custom-scrollbar max-h-[220px]">
                            {searchQuery ? (
                                <div className="space-y-2">
                                    <div className="px-2 pb-1 text-[10px] font-bold text-muted-foreground uppercase tracking-tight">
                                        Global Search Results
                                    </div>
                                    {handleGlobalSearch(searchQuery).length > 0 ? (
                                        handleGlobalSearch(searchQuery).map((res) => (
                                            <button
                                                key={res.id + res.name}
                                                onClick={() => handleRoomSelect(res.id, res.name, res.original_id)}
                                                className="w-full p-3 rounded-lg border border-border hover:border-primary/50 hover:bg-primary/5 transition-all text-left flex items-center justify-between bg-card/40"
                                            >
                                                <div className="flex items-center gap-3">
                                                    {/* Icon based on Match Type */}
                                                    <div className="p-2 rounded-lg bg-primary/10 text-primary shrink-0">
                                                        {res.matchType === 'faculty' ? (
                                                            res.image ? <div className="w-5 h-5 rounded-full overflow-hidden bg-cover" style={{ backgroundImage: `url(${res.image})` }} /> : <UserCheck className="h-5 w-5" />
                                                        ) : res.matchType === 'amenity' ? (
                                                            <MapPin className="h-5 w-5" />
                                                        ) : (
                                                            <Building2 className="h-5 w-5" />
                                                        )}
                                                    </div>
                                                    <div>
                                                        <div className="text-sm font-medium lg:text-base">{res.name}</div>
                                                        <div className="text-[10px] lg:text-xs text-muted-foreground uppercase">{res.sub}</div>
                                                    </div>
                                                </div>
                                                <ChevronRight className="h-3 w-3 text-muted-foreground" />
                                            </button>
                                        ))
                                    ) : (
                                        <div className="p-4 rounded-xl bg-muted/30 border border-dashed border-border text-center text-sm text-muted-foreground">
                                            No matches found. Try selecting a department below.
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <div className="grid grid-cols-1 gap-2">
                                    {departmentsData.departments.map((dept) => (
                                        <button
                                            key={dept.id}
                                            onClick={() => handleDeptSelect(dept.id, dept.name)}
                                            className="w-full p-4 rounded-xl border border-primary/20 bg-primary/5 hover:bg-primary/10 transition-all text-left flex items-center justify-between group h-auto min-h-[4rem]"
                                        >
                                            <div className="flex items-center gap-3 flex-1 min-w-0 pr-3">
                                                <div className="p-2 rounded-lg bg-primary/10 text-primary shrink-0">
                                                    <Building2 className="h-5 w-5" />
                                                </div>
                                                <span className="font-medium text-sm lg:text-base whitespace-normal break-words hyphens-auto leading-tight">{dept.name}</span>
                                            </div>
                                            <ChevronRight className="h-4 w-4 text-muted-foreground group-hover:translate-x-1 transition-transform shrink-0" />
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                )}

                {step === 2 && !isTyping && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2 animate-in zoom-in-95 duration-300 max-h-[35vh] overflow-y-auto pr-1 custom-scrollbar">
                        {categories.map((cat) => (
                            <button
                                key={cat.id}
                                onClick={() => handleCategorySelect(cat.id, cat.label)}
                                className="w-full p-4 rounded-xl border border-primary/20 bg-primary/5 hover:bg-primary/10 transition-all text-left flex items-center justify-between group"
                            >
                                <div className="flex items-center gap-3">
                                    <div className="p-2 rounded-lg bg-primary/10 text-primary">
                                        {cat.icon}
                                    </div>
                                    <span className="font-medium text-sm lg:text-base">{cat.label}</span>
                                </div>
                                <ChevronRight className="h-4 w-4 text-muted-foreground group-hover:translate-x-1 transition-transform" />
                            </button>
                        ))}
                    </div>
                )}

                {step === 3 && !isTyping && (
                    <div className="space-y-4 animate-in zoom-in-95 duration-300">
                        <div className="relative">
                            <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                            <input
                                type="text"
                                placeholder={t("search_placeholder")}
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                className="w-full pl-10 pr-4 py-3 rounded-xl border-2 border-border bg-background/50 backdrop-blur-sm focus:border-primary outline-none transition-all text-sm lg:text-base"
                                autoFocus
                            />
                        </div>

                        <div className="max-h-56 lg:max-h-72 overflow-y-auto space-y-2 pr-2 custom-scrollbar">
                            {/* Search Results Logic */}
                            {searchResults.length > 0 ? (
                                <>
                                    {searchQuery.toLowerCase().trim() === "office" && (
                                        <div className="px-3 py-2 mb-2 rounded-lg bg-primary/5 border border-primary/10 text-[11px] lg:text-xs text-primary flex items-center gap-2 animate-in fade-in slide-in-from-top-1">
                                            <Bot className="h-3 w-3" />
                                            <span>{t("hod_office_redirect")}</span>
                                        </div>
                                    )}
                                    <div className="px-2 pb-1 text-[10px] font-bold text-muted-foreground uppercase tracking-tight">
                                        {t("matching_results")}
                                    </div>
                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                                        {searchResults.map((res) => (
                                            <button
                                                key={res.id + res.name}
                                                onClick={() => handleRoomSelect(res.id, res.name, res.original_id)}
                                                className="w-full p-3 rounded-lg border border-border hover:border-primary/50 hover:bg-primary/5 transition-all text-left flex items-center justify-between"
                                            >
                                                <div>
                                                    <div className="text-sm font-medium lg:text-base">{res.name}</div>
                                                    <div className="text-[10px] lg:text-xs text-muted-foreground uppercase">{res.sub}</div>
                                                </div>
                                                <ChevronRight className="h-3 w-3 text-muted-foreground" />
                                            </button>
                                        ))}
                                    </div>
                                </>
                            ) : (
                                <div className="p-4 rounded-xl bg-muted/30 border border-dashed border-border space-y-3">
                                    <p className="text-xs lg:text-sm text-muted-foreground leading-relaxed">
                                        {selectedCategory === "office"
                                            ? t("no_office")
                                            : t("no_match")}
                                    </p>

                                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-2">
                                        {(selectedCategory === "office" || searchQuery === "") && (
                                            <>
                                                {selectedDeptId === "common" ? (
                                                    null
                                                ) : (
                                                    <>
                                                        <button
                                                            onClick={() => setSearchQuery("HOD")}
                                                            className="p-2 text-xs text-left rounded-md bg-background border border-border hover:border-primary/50 text-primary transition-all flex items-center gap-2"
                                                        >
                                                            <Briefcase className="h-3 w-3" />
                                                            {t("hod_cabin")}
                                                        </button>
                                                        <button
                                                            onClick={() => setSearchQuery("Staff")}
                                                            className="p-2 text-xs text-left rounded-md bg-background border border-border hover:border-primary/50 text-primary transition-all flex items-center gap-2"
                                                        >
                                                            <Briefcase className="h-3 w-3" />
                                                            {t("staff_room")}
                                                        </button>
                                                    </>
                                                )}
                                            </>
                                        )}
                                    </div>

                                    {searchQuery !== "" && (
                                        <button
                                            onClick={() => setSearchQuery("")}
                                            className="w-full py-2 text-[10px] font-bold uppercase tracking-widest text-primary hover:underline"
                                        >
                                            {t("clear_search")}
                                        </button>
                                    )}
                                </div>
                            )}
                        </div>
                    </div>
                )}

                {step === 4 && !isTyping && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2 animate-in zoom-in-95 duration-300 max-h-[35vh] overflow-y-auto pr-1 custom-scrollbar">
                        {locationsData.startingPoints.map((loc) => (
                            <button
                                key={loc.id}
                                onClick={() => handleStartSelect(loc.id, loc.name)}
                                className="w-full p-4 rounded-xl border border-primary/20 bg-primary/5 hover:bg-primary/10 transition-all text-left flex items-center justify-between group"
                            >
                                <div className="flex items-center gap-3">
                                    <div className="p-2 rounded-lg bg-primary/10 text-primary">
                                        <MapPin className="h-5 w-5" />
                                    </div>
                                    <div>
                                        <div className="font-medium text-sm lg:text-base">{loc.name}</div>
                                        <div className="text-[10px] lg:text-xs text-muted-foreground">{loc.description}</div>
                                    </div>
                                </div>
                                <ChevronRight className="h-4 w-4 text-muted-foreground group-hover:translate-x-1 transition-transform" />
                            </button>
                        ))}
                    </div>
                )}

                {step === 5 && !isTyping && (
                    <div className="animate-in zoom-in-95 duration-300">
                        <button
                            onClick={handleStartClick}
                            className="w-full py-4 rounded-xl bg-primary text-primary-foreground font-bold text-lg shadow-lg shadow-primary/20 hover:scale-[1.02] active:scale-[0.98] transition-all flex items-center justify-center gap-3 lg:w-1/2 lg:mx-auto"
                        >
                            <Navigation className="h-5 w-5" />
                            {t("start_nav")}
                        </button>
                    </div>
                )}
            </div>

            {/* Visitor Log Modal */}
            <Dialog open={showVisitorForm} onOpenChange={setShowVisitorForm}>
                <DialogContent className="sm:max-w-md">
                    <DialogHeader>
                        <DialogTitle>{t("visitor_entry")}</DialogTitle>
                        <DialogDescription>
                            Please provide your details before entering the premises.
                        </DialogDescription>
                    </DialogHeader>
                    <form onSubmit={handleVisitorSubmit} className="space-y-4">
                        <div className="space-y-2">
                            <Label htmlFor="visitor-name">{t("enter_name")} <span className="text-destructive">*</span></Label>
                            <Input
                                id="visitor-name"
                                placeholder="Enter your name"
                                value={visitorName}
                                onChange={(e) => setVisitorName(e.target.value)}
                                required
                            />
                        </div>
                        <div className="space-y-2">
                            <Label htmlFor="visitor-address">Address (Optional)</Label>
                            <Input
                                id="visitor-address"
                                placeholder="Your city or area"
                                value={visitorAddress}
                                onChange={(e) => setVisitorAddress(e.target.value)}
                            />
                        </div>
                        <div className="space-y-2">
                            <Label htmlFor="visitor-mobile">{t("enter_mobile")} (Optional)</Label>
                            <Input
                                id="visitor-mobile"
                                placeholder="9876543210"
                                value={visitorMobile}
                                onChange={(e) => setVisitorMobile(e.target.value)}
                                type="tel"
                            />
                        </div>
                        <div className="flex justify-end gap-2 pt-2">
                            <Button type="button" variant="ghost" onClick={() => setShowVisitorForm(false)} disabled={isSubmittingVisitor}>
                                {t("cancel")}
                            </Button>
                            <Button type="submit" disabled={isSubmittingVisitor}>
                                {isSubmittingVisitor && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                                {t("submit")}
                            </Button>
                        </div>
                    </form>
                </DialogContent>
            </Dialog>

            {/* Expanded Image Modal */}
            <Dialog open={!!expandedImage} onOpenChange={() => setExpandedImage(null)}>
                <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-hidden flex flex-col p-0 bg-black/90 border-primary/20">
                    <button
                        onClick={() => setExpandedImage(null)}
                        className="absolute top-4 right-4 p-2 rounded-full bg-primary hover:bg-primary/80 text-primary-foreground transition-colors z-50"
                    >
                        <X className="h-5 w-5" />
                    </button>
                    <div className="flex items-center justify-center flex-1 p-4">
                        {expandedImage && (
                            <div className="flex flex-col items-center justify-center w-full h-full">
                                <img
                                    src={expandedImage.url}
                                    alt={expandedImage.name}
                                    className="max-w-full max-h-[80vh] object-contain rounded-lg shadow-2xl"
                                />
                                <p className="mt-4 text-center text-foreground text-sm font-medium">{expandedImage.name}</p>
                            </div>
                        )}
                    </div>
                </DialogContent>
            </Dialog>
        </div>
    );
};

export default ChatNavigator;
