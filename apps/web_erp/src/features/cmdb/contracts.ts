export type HealthStatus = "HEALTHY" | "DEGRADED" | "DOWN" | "UNKNOWN";

export interface CmdbAsset {
  ciId: string;
  name: string;
  ciClass: "NETWORK" | "COMPUTE" | "IOT_PROBE" | "STORAGE" | "APP_SERVICE";
  healthStatus: HealthStatus;
}
