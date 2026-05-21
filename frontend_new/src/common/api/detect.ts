import { http } from "@/common/http";

export interface BoundingBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  confidence: number;
  class_name?: string;
}

export interface DetectResult {
  id: number;
  detect_type: string;
  image_url: string;
  result_image_url: string;
  count: number;
  confidence_avg: number;
  created_at: string;
  boxes: BoundingBox[];
}

export interface HistoryResponse {
  items: DetectResult[];
  total: number;
}

export const DetectService = {
  detect(file: File): Promise<DetectResult> {
    const form = new FormData();
    form.append("file", file);
    return fetch("/api/detect", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${localStorage.getItem("teek:v") ? JSON.parse(localStorage.getItem("teek:v") || "{}").accessToken || "" : ""}`,
      },
      body: form,
    }).then(async res => {
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "检测失败");
      }
      return res.json();
    });
  },

  getHistory(page = 1, pageSize = 10): Promise<HistoryResponse> {
    return http.get("/detect/history", {
      params: { page, page_size: pageSize },
    }) as Promise<HistoryResponse>;
  },

  deleteRecord(id: number): Promise<unknown> {
    return http.delete(`/detect/${id}`) as Promise<unknown>;
  },
};
