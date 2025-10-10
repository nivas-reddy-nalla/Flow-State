use base64::{engine::general_purpose, Engine as _};
use screenshots::Screen;
use image::ColorType;

pub fn capture_primary_screen_base64_png() -> Result<String, String> {
  // Get first screen
  let screens = Screen::all().map_err(|e| e.to_string())?;
  let screen = screens.first().ok_or_else(|| "No screens detected".to_string())?;

  // Capture to an ImageBuffer<RGBA8>
  let img_buf = screen.capture().map_err(|e| e.to_string())?;
  let width = img_buf.width();
  let height = img_buf.height();

  // Convert BGRA -> RGBA and encode as PNG
  let bgra = img_buf.into_raw();
  let mut rgba: Vec<u8> = Vec::with_capacity(bgra.len());
  for chunk in bgra.chunks_exact(4) {
    let b = chunk[0];
    let g = chunk[1];
    let r = chunk[2];
    let a = chunk[3];
    rgba.extend_from_slice(&[r, g, b, a]);
  }

  let mut png_bytes: Vec<u8> = Vec::new();
  {
    let encoder = image::codecs::png::PngEncoder::new(&mut png_bytes);
    encoder
      .encode(&rgba, width, height, ColorType::Rgba8)
      .map_err(|e| e.to_string())?;
  }

  Ok(general_purpose::STANDARD.encode(png_bytes))
}
