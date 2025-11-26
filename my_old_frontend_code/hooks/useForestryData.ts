"use client";

import { useEffect } from "react";
import { useForestryStore } from "../store/forestryStore";
import { transformForestryData, calculateStats } from "../utils/forestryDataTransform";

export function useForestryData() {
  const { data, stats, isLoading, error, setData, setLoading, setError } = useForestryStore();

  useEffect(() => {
    if (data.length > 0) return;

    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Load JSON file from public folder (works in static export)
        const response = await fetch("/foresty_data.json");
        
        if (!response.ok) {
          throw new Error(`Failed to load data: ${response.status} ${response.statusText}`);
        }
        
        const rawData = await response.json();
        
        // Transform raw data to ForestryRecord[]
        const transformedData = transformForestryData(rawData);
        
        // Calculate statistics
        const calculatedStats = calculateStats(transformedData);
        
        // Set data in store
        setData(transformedData, calculatedStats);
        
        console.log("✅ Data loaded:", transformedData.length, "records");
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : "Network error while fetching data";
        setError(errorMessage);
        console.error("❌ Error loading forestry data:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [data.length, setData, setLoading, setError]);

  return { data, stats, isLoading, error };
}

export function useFilteredData() {
  const filteredData = useForestryStore((state) => state.filteredData);
  return filteredData();
}

export function useNationalAverage() {
  const getNationalAverageByYear = useForestryStore((state) => state.getNationalAverageByYear);
  return getNationalAverageByYear();
}

export function useWilayaRanking(year: number) {
  const getWilayaRanking = useForestryStore((state) => state.getWilayaRanking);
  return getWilayaRanking(year);
}

export function useRegionStats(year: number) {
  const getRegionStats = useForestryStore((state) => state.getRegionStats);
  return getRegionStats(year);
}

