export type UploadResponse = {
  judgment_id: number;
};

export type JudgmentReviewElement = {
  id: number;
  judgment_id: number;
  element_type: string;
  extracted_value: string;
  confidence_score: number;
  source_page: number | null;
  source_bbox: Record<string, unknown> | null;
  source_quote: string | null;
  verification_status: string;
  verified_value: string | null;
};

export type JudgmentReviewActionPlan = {
  id: number;
  judgment_id: number;
  response_category: string;
  action_nature: string;
  responsible_department: string;
  deadline_date: string | null;
  working_days_remaining: number | null;
  is_verified: boolean;
  generated_summary: string;
};

export type JudgmentReviewOut = {
  id: number;
  case_number: string | null;
  court_name: string | null;
  judgment_date: string | null;
  status: string;
  pdf_url: string | null;
  extracted_elements: JudgmentReviewElement[];
  action_plan: JudgmentReviewActionPlan | null;
};

export type VerifyRequest = {
  element_id: number;
  action: "approve" | "edit" | "reject";
  corrected_value?: string;
};

export type VerifyResponse = {
  success: boolean;
  judgment_status: string;
  all_elements_decided: boolean;
};

export type DashboardItem = {
  judgment_id: number;
  case_number: string | null;
  court_name: string | null;
  response_type: string;
  department: string;
  deadline_date: string | null;
  working_days_remaining: number | null;
  action_summary: string;
};

export type DashboardResponse = {
  items: DashboardItem[];
};

