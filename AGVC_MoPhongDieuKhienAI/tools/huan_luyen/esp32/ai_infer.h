// ===========================================================================
//  ai_infer.h – Suy luận mạng nơ-ron MLP trên vi điều khiển (không cần thư viện)
//  Bộ môn Điện lạnh – Khoa Điện – Trường Cao đẳng nghề An Giang
// ---------------------------------------------------------------------------
//  Công thức mỗi lớp:  a_out[j] = ReLU( b[j] + Σ_i a_in[i] * W[i][j] )
//  (lớp cuối không dùng ReLU). Đầu vào được chuẩn hoá z = (x - mean)/scale,
//  đầu ra được giải chuẩn hoá y = z*scale + mean – đúng như StandardScaler (Python).
//  Mô hình 8-24-16-3 ≈ 670 phép nhân, ESP32-S3 tính mất khoảng 20–40 µs.
// ===========================================================================
#pragma once
#include <math.h>
#include "model_ac_inverter.h"   // chép từ ../ket_qua/

// x: AI_N_IN giá trị thật  ->  y: AI_N_OUT giá trị thật
static inline void aiPredict(const float *x, float *y) {
  float a[AI_MAX_WIDTH], b[AI_MAX_WIDTH];
  for (int i = 0; i < AI_N_IN; i++) a[i] = (x[i] - AI_X_MEAN[i]) / AI_X_SCALE[i];
  for (int l = 0; l < AI_N_LAYERS; l++) {
    const int nIn = AI_SIZES[l], nOut = AI_SIZES[l + 1];
    const float *W = AI_W[l];
    const float *B = AI_B[l];
    for (int j = 0; j < nOut; j++) {
      float s = B[j];
      for (int i = 0; i < nIn; i++) s += a[i] * W[i * nOut + j];
      b[j] = (l < AI_N_LAYERS - 1 && s < 0.0f) ? 0.0f : s;     // ReLU cho lớp ẩn
    }
    for (int j = 0; j < nOut; j++) a[j] = b[j];
  }
  for (int k = 0; k < AI_N_OUT; k++) y[k] = a[k] * AI_Y_SCALE[k] + AI_Y_MEAN[k];
}

// Kiểm tra nchk đầu vào đầu tiên có nằm trong vùng dữ liệu đã huấn luyện (nới rộng margin)
// Ngoài vùng này mô hình "đoán mò" -> bộ điều khiển chuyển về logic mờ.
static inline bool aiInRange(const float *x, int nchk, float margin = 0.10f) {
  for (int i = 0; i < nchk && i < AI_N_IN; i++) {
    if (isnan(x[i])) return false;
    float span = AI_X_MAX[i] - AI_X_MIN[i];
    if (x[i] < AI_X_MIN[i] - margin * span || x[i] > AI_X_MAX[i] + margin * span) return false;
  }
  return true;
}

// Tự kiểm tra: tính lại các vector mẫu do Python xuất, trả về sai lệch tương đối lớn nhất
static inline float aiSelfTest() {
  float maxErr = 0.0f, y[AI_N_OUT];
  for (int t = 0; t < AI_N_TEST; t++) {
    aiPredict(&AI_TEST_X[t * AI_N_IN], y);
    for (int k = 0; k < AI_N_OUT; k++) {
      float ref = AI_TEST_Y[t * AI_N_OUT + k];
      float err = fabsf(y[k] - ref) / (fabsf(ref) + AI_Y_SCALE[k] * 0.01f);
      if (err > maxErr) maxErr = err;
    }
  }
  return maxErr;
}
