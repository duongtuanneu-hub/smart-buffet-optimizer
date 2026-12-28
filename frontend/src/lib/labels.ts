import { ApiError } from "@/api/client";
import type { Allergen, AllergenAnswer, DishGroup, EatingStyle, Verdict } from "@/api/client";

export const HEADLINES: Record<Verdict, string> = {
  worth_it: "Đáng tiền với bạn",
  leaning_worth_it: "Nghiêng về đáng",
  leaning_not_worth_it: "Nghiêng về không đáng",
  not_worth_it: "Không đáng với bạn",
  insufficient_data: "Chưa đủ dữ liệu",
};

export const STYLES: Record<EatingStyle, { name: string; hint: string }> = {
  balanced: { name: "Cân bằng", hint: "Đổi món và có rau" },
  max_value: { name: "Giá trị cao nhất", hint: "Ưu tiên món đắt tiền" },
  personalized: { name: "Theo sở thích", hint: "Theo số sao bạn cho" },
};
export const STYLE_ORDER: EatingStyle[] = ["balanced", "max_value", "personalized"];

export const GROUPS: Record<DishGroup, string> = {
  crustacean: "Tôm, cua, ghẹ",
  mollusc: "Mực, ốc, sò, hàu",
  fish: "Cá",
  meat: "Thịt",
  vegetable: "Rau, nấm",
  starch: "Cơm, mì, bánh",
  dimsum: "Dimsum",
  dessert: "Tráng miệng",
};
export const GROUP_ORDER = Object.keys(GROUPS) as DishGroup[];

export const ALLERGENS: Record<Allergen, string> = {
  crustaceans: "Giáp xác (tôm, cua, ghẹ)",
  molluscs: "Nhuyễn thể (mực, ốc, hàu)",
  fish: "Cá",
  eggs: "Trứng",
  milk: "Sữa",
  gluten: "Gluten (lúa mì)",
  peanuts: "Đậu phộng",
  soybeans: "Đậu nành",
  nuts: "Các loại hạt",
  sesame: "Mè",
  celery: "Cần tây",
  mustard: "Mù tạt",
  sulphites: "Sulphite",
  lupin: "Đậu lupin",
};
export const ALLERGEN_ORDER = Object.keys(ALLERGENS) as Allergen[];

export const ANSWERS: Record<AllergenAnswer, string> = {
  contains: "Có",
  not_reported: "Nhà hàng nói không dùng",
  unanswered: "Nhà hàng không rõ",
};

export const CONFIDENCE = { low: "thấp", medium: "trung bình", high: "cao" } as const;

const FIELDS: Record<string, string> = {
  name: "Tên",
  new_name: "Tên mới",
  list_price: "Giá vé",
  surcharge_percent: "Phụ thu",
  tax_percent: "Thuế",
  price_per_kg: "Giá mỗi kg",
  precooked_price_per_kg: "Giá chế biến sẵn",
  portion_g: "Khối lượng một phần",
  edible_ratio: "Phần ăn được",
  max_portions: "Số phần tối đa",
  tier_ids: "Hạng vé",
  capacity_g: "Sức ăn",
  payable_price: "Giá vé",
};

/** Says what happened and what to do next. */
export function explain(error: unknown): string {
  if (!(error instanceof ApiError)) return "Có lỗi ngoài dự kiến. Hãy tải lại trang.";
  switch (error.code) {
    case "network":
      return "Không kết nối được với ứng dụng trên máy này. Kiểm tra cửa sổ Terminal còn chạy không, rồi thử lại.";
    case "storage_busy":
      return "Dữ liệu đang được ghi ở nơi khác. Thử lại sau vài giây.";
    case "storage_unavailable":
      return "Không đọc hoặc ghi được file dữ liệu trên máy.";
    case "not_found":
      return "Không tìm thấy mục này. Có thể nó đã bị xóa.";
    case "conflict":
      return "Thay đổi này trái với dữ liệu đang có, ví dụ trùng tên hoặc món vừa được sửa. Tải lại rồi kiểm tra.";
    case "payload_too_large":
      return "File lớn hơn 2 MB. Hãy tách thực đơn thành nhiều file.";
    case "unsupported_media_type":
      return "File này không phải CSV. Trong Excel, chọn lưu dạng CSV UTF-8.";
    case "validation_error": {
      const field = FIELDS[error.field?.split(".").pop() ?? ""];
      return field
        ? `${field} chưa hợp lệ. Sửa ô này rồi thử lại.`
        : "Có ô nhập chưa hợp lệ. Kiểm tra lại rồi thử lại.";
    }
    default:
      return "Ứng dụng không xử lý được yêu cầu. Thử lại, hoặc khởi động lại ứng dụng.";
  }
}
