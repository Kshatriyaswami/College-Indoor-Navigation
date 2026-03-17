# SNJB Indoor Navigation System (Pathfinder)

## 🏫 SIMPLE BUILDING NAVIGATION EXPLANATION
*(A human-friendly guide for students, visitors, and parents)*

### 🟢 How the Building is Organized (Big Picture)
* The college building has **multiple floors**: Basement, Ground, First, Second, Third.
* All floors are connected using **Stairs** and a **Lift**.
* There is a **main entrance** on the Ground Floor.
* Every floor has clearly defined **rooms**, **labs**, **classrooms**, **offices**, **toilets**, and a **main corridor** connecting everything.

### 🟤 Basement Floor (Foundation Level)
* **What's here:** Mechanical-related labs (AutoCAD, Applied Mechanics), Classrooms, Central Store, Distribution Center.
* **How to move:** Go down via stairs/lift. Follow the main passage. Rooms are on left/right.

### 🟢 Ground Floor (Main Access Floor)
* **What's here:** **Main Entrance**, Principal/Admin Offices, Library, Major Labs, TPO/Waiting Hall.
* **How to move:** Enter from Main Entrance. Walk straight. Left → Academic/Labs, Right → Workshops. Stairs/Lift are centrally located.

### 🔵 First Floor (Computer / Electronics)
* **What's here:** Computer/Electronics Labs, HOD Cabins, Faculty Rooms, Classrooms.
* **How to move:** Take stairs/lift up. Follow the long straight corridor. Rooms are linear on both sides.

### 🟣 Second Floor (Academic)
* **What's here:** Computer Centers, Physics Room, Classrooms (grouped together), Exam Section.
* **How to move:** Quieter floor, mainly for lectures. Labs are at corridor ends.

### 🔴 Third Floor (Events)
* **What's here:** **Auditorium**, Reading Room, Medical Counseling.
* **How to move:** Top floor. Auditorium is the largest space.

### 🧭 Navigation Golden Rule
> **"Go straight → take stairs → turn left → room is on right"**
> If a human can walk it easily, the map shows it simply.

---

## Technical Overview

A web-based indoor navigation system for SNJB College buildings. It provides step-by-step directions to find classrooms, labs, and offices across multiple floors.

## Features

- **Step-by-Step Navigation**: Clear text instructions for every turn.
- **Interactive Maps**: Floor maps with dynamic highlighting of the current path and destination.
- **Desktop Dashboard**: Full-screen split layout for larger screens with immersive visual elements.
- **Smart Floor Switching**: Automatic and manual floor controls for seamless multi-story navigation.
- **Point-to-Point Progress**: Visual stepper showing detailed progress from start to destination.
- **Smart Chat Assistant**: Conversational interface to find departments, rooms, and faculty easily.
- **Voice Assistance**: Text-to-speech support for reading instructions aloud.
- **Dark & Light Mode**: Professional blue-themed designs for both day and night viewing.
- **Floor Indicators**: Visual cue for current floor status.

## Technologies Used

- **Framework**: React with Vite
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: shadcn-ui + Lucide Icons
- **Routing**: React Router DOM

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd college-indoor-navigation
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run the development server**
   ```bash
   npm run dev
   ```

4. **Build for production**
   ```bash
   npm run build
   ```

## Project Structure

- `public/maps/`: SVG map files for each floor.
- `src/data/`: JSON data for routes, rooms, locations, and floors.
- `src/components/`: Reusable UI components (FloorMap, NavigationSteps, etc.).
- `src/pages/`: Main application pages.

## License

Private / Internal Use
