import { create } from "zustand";

export interface ForestryRecord {
  id: string;
  country: string;
  wilayaCode: number;
  wilayaName: string;
  status: string;
  shapeArea: number;
  shapeLeng: number;
  mean: number;
  year: number;
  region: string;
}

export interface ForestryStats {
  totalRecords: number;
  years: number[];
  wilayas: string[];
  yearRange: { min: number; max: number };
  meanRange: { min: number; max: number };
}

interface ForestryStore {
  // Data
  data: ForestryRecord[];
  stats: ForestryStats | null;
  isLoading: boolean;
  error: string | null;
  
  // Filters
  selectedYear: number | null;
  selectedWilaya: string | null;
  selectedRegion: string | null;
  searchQuery: string;
  meanRange: [number, number] | null;
  
  // UI State
  activeSection: string;
  theme: "light" | "dark";
  sidebarOpen: boolean;
  selectedWilayaForMap: string | null;
  comparisonWilayas: string[];
  
  // Actions
  setData: (data: ForestryRecord[], stats: ForestryStats) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setSelectedYear: (year: number | null) => void;
  setSelectedWilaya: (wilaya: string | null) => void;
  setSelectedRegion: (region: string | null) => void;
  setSearchQuery: (query: string) => void;
  setMeanRange: (range: [number, number] | null) => void;
  setActiveSection: (section: string) => void;
  toggleTheme: () => void;
  setSidebarOpen: (open: boolean) => void;
  setSelectedWilayaForMap: (wilaya: string | null) => void;
  addComparisonWilaya: (wilaya: string) => void;
  removeComparisonWilaya: (wilaya: string) => void;
  clearComparisonWilayas: () => void;
  
  // Computed
  filteredData: () => ForestryRecord[];
  getDataByYear: (year: number) => ForestryRecord[];
  getDataByWilaya: (wilaya: string) => ForestryRecord[];
  getNationalAverageByYear: () => { year: number; mean: number }[];
  getWilayaRanking: (year: number) => ForestryRecord[];
  getRegionStats: (year: number) => { region: string; mean: number; count: number }[];
}

export const useForestryStore = create<ForestryStore>((set, get) => ({
  // Initial state
  data: [],
  stats: null,
  isLoading: true,
  error: null,
  
  selectedYear: null,
  selectedWilaya: null,
  selectedRegion: null,
  searchQuery: "",
  meanRange: null,
  
  activeSection: "dashboard",
  theme: "light",
  sidebarOpen: true,
  selectedWilayaForMap: null,
  comparisonWilayas: [],
  
  // Actions
  setData: (data, stats) => set({ data, stats, selectedYear: stats.yearRange.max }),
  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
  setSelectedYear: (selectedYear) => set({ selectedYear }),
  setSelectedWilaya: (selectedWilaya) => set({ selectedWilaya }),
  setSelectedRegion: (selectedRegion) => set({ selectedRegion }),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  setMeanRange: (meanRange) => set({ meanRange }),
  setActiveSection: (activeSection) => set({ activeSection }),
  toggleTheme: () => set((state) => ({ theme: state.theme === "light" ? "dark" : "light" })),
  setSidebarOpen: (sidebarOpen) => set({ sidebarOpen }),
  setSelectedWilayaForMap: (selectedWilayaForMap) => set({ selectedWilayaForMap }),
  addComparisonWilaya: (wilaya) => set((state) => ({
    comparisonWilayas: state.comparisonWilayas.includes(wilaya) 
      ? state.comparisonWilayas 
      : [...state.comparisonWilayas, wilaya].slice(0, 5)
  })),
  removeComparisonWilaya: (wilaya) => set((state) => ({
    comparisonWilayas: state.comparisonWilayas.filter((w) => w !== wilaya)
  })),
  clearComparisonWilayas: () => set({ comparisonWilayas: [] }),
  
  // Computed functions
  filteredData: () => {
    const { data, selectedYear, selectedWilaya, selectedRegion, searchQuery, meanRange } = get();
    
    return data.filter((record) => {
      if (selectedYear && record.year !== selectedYear) return false;
      if (selectedWilaya && record.wilayaName !== selectedWilaya) return false;
      if (selectedRegion && record.region !== selectedRegion) return false;
      if (searchQuery && !record.wilayaName.toLowerCase().includes(searchQuery.toLowerCase())) return false;
      if (meanRange && (record.mean < meanRange[0] || record.mean > meanRange[1])) return false;
      return true;
    });
  },
  
  getDataByYear: (year) => get().data.filter((d) => d.year === year),
  
  getDataByWilaya: (wilaya) => get().data.filter((d) => d.wilayaName === wilaya),
  
  getNationalAverageByYear: () => {
    const { data, stats } = get();
    if (!stats) return [];
    
    return stats.years.map((year) => {
      const yearData = data.filter((d) => d.year === year);
      const mean = yearData.reduce((sum, d) => sum + d.mean, 0) / yearData.length;
      return { year, mean };
    });
  },
  
  getWilayaRanking: (year) => {
    const yearData = get().data.filter((d) => d.year === year);
    return [...yearData].sort((a, b) => b.mean - a.mean);
  },
  
  getRegionStats: (year) => {
    const yearData = get().data.filter((d) => d.year === year);
    const regions = ["Nord", "Hauts-Plateaux", "Sud"];
    
    return regions.map((region) => {
      const regionData = yearData.filter((d) => d.region === region);
      const mean = regionData.length > 0 
        ? regionData.reduce((sum, d) => sum + d.mean, 0) / regionData.length 
        : 0;
      return { region, mean, count: regionData.length };
    });
  },
}));

