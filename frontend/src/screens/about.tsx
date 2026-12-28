import { Plate } from "@/components/plate";
import { credits } from "@/lib/food-images";

export function About() {
  return (
    <div className="edge pt-6 pb-16">
      <h1>Cách tính và dữ liệu</h1>
      <div className="mt-8 grid max-w-3xl gap-10">
        <section>
          <h2>Con số nói lên điều gì</h2>
          <p className="mt-3">
            Ứng dụng cộng giá bán lẻ tham chiếu của nguyên liệu trong phần bạn ăn được, rồi so với
            giá vé. Tiền công, không gian, phục vụ và đồ uống không được tính. Đây không phải giá
            nhập của nhà hàng.
          </p>
          <p className="mt-3">
            Khối lượng một phần và tỷ lệ ăn được phần lớn là giả định. Vì vậy kết quả luôn có mức
            thấp và mức cao. Độ chính xác so với bữa ăn thật chưa được đo.
          </p>
        </section>
        <section>
          <h2>Dị ứng</h2>
          <p className="mt-3">
            Món có chất bạn khai, hoặc chưa hỏi rõ nhà hàng, đều bị loại khỏi gợi ý. Món còn lại vẫn
            có thể nhiễm chéo khi chế biến. Kết quả không thay cho việc hỏi trực tiếp nhà hàng.
          </p>
        </section>
        <section>
          <h2>Riêng tư</h2>
          <p className="mt-3">
            Sức ăn, dị ứng, món không ăn và số sao chỉ nằm trong bộ nhớ của trang này. Chúng không
            được lưu, không vào địa chỉ trang và mất khi bạn đóng trang. Câu trả lời của nhà hàng về
            một món được lưu cùng thực đơn, không ghi ai đã hỏi.
          </p>
        </section>
        <section>
          <h2>Nguồn ảnh</h2>
          <p className="mt-3 text-soft">
            Ảnh chỉ để minh họa, đã cắt tròn và thu nhỏ. Món chưa có ảnh đúng thì hiện đĩa trống.
          </p>
          <ul className="mt-4 grid gap-4 sm:grid-cols-2">
            {credits.map((credit) => (
              <li key={credit.id} className="grid grid-cols-[56px_1fr] items-center gap-4">
                <Plate dish={credit.dish} sizes="56px" />
                <p className="text-sm">
                  <b>{credit.dish}</b>
                  <br />
                  <a className="text-gold-ink underline" href={credit.source} target="_blank" rel="noreferrer noopener">
                    {credit.title ?? "Ảnh gốc"}
                  </a>{" "}
                  của {credit.by},{" "}
                  {credit.licenceUrl ? (
                    <a className="text-gold-ink underline" href={credit.licenceUrl} target="_blank" rel="noreferrer noopener">
                      {credit.licence}
                    </a>
                  ) : (
                    credit.licence
                  )}
                </p>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
