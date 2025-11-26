// app/utils/forestryDataTransform.ts
import { ForestryRecord, ForestryStats } from "../store/forestryStore";

// Region classification based on wilaya code
export const getRegion = (wilayaCode: number): string => {
  const nordWilayas = [2, 6, 9, 10, 13, 15, 16, 18, 21, 23, 24, 25, 27, 31, 35, 36, 42, 46];
  const hautsPlateauxWilayas = [4, 5, 12, 14, 17, 19, 20, 22, 26, 28, 29, 32, 34, 38, 40, 41, 43, 44, 45, 48];
  const sudWilayas = [1, 3, 7, 8, 11, 30, 33, 37, 39, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58];
  
  if (nordWilayas.includes(wilayaCode)) return "Nord";
  if (hautsPlateauxWilayas.includes(wilayaCode)) return "Hauts-Plateaux";
  if (sudWilayas.includes(wilayaCode)) return "Sud";
  return "Autre";
};

// Extract wilaya code from ADM1_CODE (e.g., 341 -> 1, 342 -> 2, etc.)
export const extractWilayaCode = (adm1Code: string | number): number => {
  const code = typeof adm1Code === "string" ? parseInt(adm1Code || "0") : adm1Code;
  // ADM1_CODE format: 3XX where XX is the wilaya number
  // e.g., 341 = Adrar (1), 342 = Chlef (2), etc.
  if (code >= 300 && code < 400) {
    return code - 340;
  }
  return code;
};

// Transform raw CSV data to ForestryRecord[]
export const transformForestryData = (rawData: Record<string, any>[]): ForestryRecord[] => {
  return rawData
    .map((row: Record<string, any>) => {
      const wilayaCode = extractWilayaCode(row["ADM1_CODE"] || row["ADM1_CODE"]);
      const wilayaName = row["ADM1_NAME"] || `Wilaya ${wilayaCode}`;
      const mean = parseFloat(row["mean"] || "0");
      const year = parseInt(row["year"] || "0");
      
      return {
        id: row["system:index"] || "",
        country: row["ADM0_NAME"] || "Algeria",
        wilayaCode,
        wilayaName,
        status: row["STATUS"] || "",
        shapeArea: parseFloat(row["Shape_Area"] || "0"),
        shapeLeng: parseFloat(row["Shape_Leng"] || "0"),
        mean: isNaN(mean) ? 0 : mean,
        year: isNaN(year) ? 0 : year,
        region: getRegion(wilayaCode),
      };
    })
    .filter((record: ForestryRecord) => record.year > 0 && record.mean > 0);
};

// Calculate statistics from transformed data
export const calculateStats = (data: ForestryRecord[]): ForestryStats => {
  if (data.length === 0) {
    return {
      totalRecords: 0,
      years: [],
      wilayas: [],
      yearRange: { min: 2000, max: 2023 },
      meanRange: { min: 0, max: 1 },
    };
  }

  const years = [...new Set(data.map((d) => d.year))].sort((a, b) => a - b);
  const wilayas = [...new Set(data.map((d) => d.wilayaName))].sort();
  const means = data.map((d) => d.mean);

  return {
    totalRecords: data.length,
    years,
    wilayas,
    yearRange: {
      min: years.length > 0 ? Math.min(...years) : 2000,
      max: years.length > 0 ? Math.max(...years) : 2023,
    },
    meanRange: {
      min: means.length > 0 ? Math.min(...means) : 0,
      max: means.length > 0 ? Math.max(...means) : 1,
    },
  };
};

