import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import OcularProtocolPanel from "~/components/assessment/protocols/OcularProtocolPanel.vue";
import RespiratoryProtocolPanel from "~/components/assessment/protocols/RespiratoryProtocolPanel.vue";
import OrthostaticProtocolPanel from "~/components/assessment/protocols/OrthostaticProtocolPanel.vue";
import JointProtocolPanel from "~/components/assessment/protocols/JointProtocolPanel.vue";

describe("DynamicProtocolPanels (FE-013)", () => {
  describe("OcularProtocolPanel.vue", () => {
    it("renders nominal tonometry inputs by default", () => {
      const wrapper = mount(OcularProtocolPanel, {
        props: {
          modelValue: {
            iop_right_eye_mmhg: 15.5,
            iop_left_eye_mmhg: 16.0,
            near_acuity_logmar: 0.0,
            amsler_grid_scotoma: false
          }
        }
      });

      expect(wrapper.text()).toContain("Ocular / SANS Protocol");
      expect(wrapper.text()).not.toContain("SANS Risk Warning");
    });

    it("displays elevated SANS alert when IOP exceeds 21 mmHg", async () => {
      const wrapper = mount(OcularProtocolPanel, {
        props: {
          modelValue: {
            iop_right_eye_mmhg: 23.4,
            iop_left_eye_mmhg: 17.0,
            near_acuity_logmar: 0.1,
            amsler_grid_scotoma: false
          }
        }
      });

      expect(wrapper.text()).toContain("Elevated IOP");
      expect(wrapper.text()).toContain("SANS Risk Warning");
      expect(wrapper.text()).toContain("23.4 mmHg");
    });

    it("emits openGuidance with tonometry_iop", async () => {
      const wrapper = mount(OcularProtocolPanel);
      const guideBtn = wrapper.find("button");
      await guideBtn.trigger("click");

      expect(wrapper.emitted("openGuidance")).toBeTruthy();
      expect(wrapper.emitted("openGuidance")![0]).toEqual(["tonometry_iop"]);
    });
  });

  describe("RespiratoryProtocolPanel.vue", () => {
    it("flags sub-optimal SpO2 when reading is below 95%", () => {
      const wrapper = mount(RespiratoryProtocolPanel, {
        props: {
          modelValue: {
            spo2_percentage: 93.5,
            respiratory_rate_bpm: 16,
            perfusion_index: 2.0
          }
        }
      });

      expect(wrapper.text()).toContain("Sub-Optimal SpO2");
      expect(wrapper.text()).toContain("ECLSS / Cabin Air Warning");
    });

    it("flags critical hypoxemia when SpO2 is below 92%", () => {
      const wrapper = mount(RespiratoryProtocolPanel, {
        props: {
          modelValue: {
            spo2_percentage: 90.0,
            respiratory_rate_bpm: 24,
            perfusion_index: 1.5
          }
        }
      });

      expect(wrapper.text()).toContain("Critical Hypoxemia");
      expect(wrapper.text()).toContain("Tachypnea");
    });
  });

  describe("OrthostaticProtocolPanel.vue", () => {
    it("reactively computes delta heart rate and systolic BP deltas", async () => {
      const wrapper = mount(OrthostaticProtocolPanel, {
        props: {
          modelValue: {
            supine_systolic_bp: 120,
            supine_diastolic_bp: 80,
            supine_heart_rate: 60,
            standing_systolic_bp: 95,
            standing_diastolic_bp: 70,
            standing_heart_rate: 98,
            delta_heart_rate: 38,
            delta_systolic_bp: 25
          }
        }
      });

      expect(wrapper.text()).toContain("+38 bpm");
      expect(wrapper.text()).toContain("25 mmHg");
      expect(wrapper.text()).toContain("Postural Tachycardia");
      expect(wrapper.text()).toContain("Orthostatic Hypotension");
    });
  });

  describe("JointProtocolPanel.vue", () => {
    it("flags POCUS ultrasound effusion and restricted ROM", () => {
      const wrapper = mount(JointProtocolPanel, {
        props: {
          modelValue: {
            joint_location: "Right Knee",
            range_of_motion_percent: 60,
            circumference_delta_cm: 2.5,
            pocus_effusion_detected: true
          }
        }
      });

      expect(wrapper.text()).toContain("POCUS Effusion");
      expect(wrapper.text()).toContain("Restricted ROM (< 70%)");
      expect(wrapper.text()).toContain("Musculoskeletal EMU Suit Contraindication");
    });
  });
});
