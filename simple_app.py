"""หน้าเว็บ VoxCPM แบบง่าย: พิมพ์ข้อความ -> ได้เสียงพูด (ใส่เสียงตัวอย่างเพื่อโคลนเสียงได้)"""
import argparse
import gradio as gr
from voxcpm import VoxCPM

p = argparse.ArgumentParser()
p.add_argument("--model", default="openbmb/VoxCPM2")
p.add_argument("--port", type=int, default=7860)
p.add_argument("--device", default="auto")
p.add_argument("--share", action="store_true")
args = p.parse_args()

print("กำลังโหลดโมเดล (ครั้งแรกจะดาวน์โหลดนานหน่อย)...")
model = VoxCPM.from_pretrained(args.model, load_denoiser=False, optimize=False, device=args.device)
SR = model.tts_model.sample_rate


def tts(text, style, ref_audio, steps, cfg):
    if not text or not text.strip():
        raise gr.Error("กรุณาพิมพ์ข้อความ")
    text = text.strip()
    if style and style.strip():
        text = f"({style.strip()}){text}"  # คำอธิบายเสียง/สไตล์ ใส่ในวงเล็บหน้าข้อความ
    wav = model.generate(
        text=text,
        reference_wav_path=ref_audio or None,
        inference_timesteps=int(steps),
        cfg_value=float(cfg),
    )
    return SR, wav


with gr.Blocks(title="VoxCPM TTS") as demo:
    gr.Markdown("# 🎙️ VoxCPM — แปลงข้อความเป็นเสียง")
    with gr.Row():
        with gr.Column():
            text = gr.Textbox(label="ข้อความ", lines=5, placeholder="พิมพ์ข้อความที่ต้องการให้อ่าน...")
            style = gr.Textbox(label="สไตล์เสียง (ไม่บังคับ)", placeholder="เช่น young woman, gentle and sweet voice")
            ref = gr.Audio(label="เสียงตัวอย่างสำหรับโคลนเสียง (ไม่บังคับ)", type="filepath")
            with gr.Accordion("ตั้งค่าขั้นสูง", open=False):
                steps = gr.Slider(4, 30, value=10, step=1, label="Inference steps (มาก = คุณภาพดีขึ้นแต่ช้า)")
                cfg = gr.Slider(1.0, 3.0, value=2.0, step=0.1, label="CFG")
            btn = gr.Button("สร้างเสียง", variant="primary")
        with gr.Column():
            out = gr.Audio(label="ผลลัพธ์", type="numpy")
    btn.click(tts, [text, style, ref, steps, cfg], out)

demo.queue().launch(server_name="0.0.0.0", server_port=args.port, share=args.share)
