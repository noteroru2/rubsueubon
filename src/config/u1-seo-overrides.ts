export interface SeoMetaOverride {
  title?: string;
  description?: string;
}

/**
 * UBON U1: narrow, GSC-backed SERP refinements.
 * Keep this list intentionally small. These overrides must not change URL ownership,
 * canonicals, redirects, or the homepage generic/near-me role.
 */
export const SERVICE_META_OVERRIDES: Record<string, SeoMetaOverride> = {
  'รับซื้อมือถือ-อุบล': {
    title: 'รับซื้อมือถือ Android อุบลราชธานี เช็กราคาก่อนนำเครื่องมาขาย',
    description: 'ขาย Samsung, OPPO, vivo หรือ Xiaomi ในอุบล ส่งรุ่น ความจุ รูปจอและขอบเครื่องทาง LINE @buyhub ถ้าจอดำให้แจ้งว่าโทรเข้าได้ไหม ก่อนนัดตรวจเครื่อง',
  },
  'รับซื้อคอมพิวเตอร์-อุบล': {
    description:
      'รับซื้อคอมพิวเตอร์มือสอง อุบลราชธานี ทั้งคอมประกอบ PC Gaming คอมสำนักงาน และ Desktop ส่ง CPU, GPU, RAM, SSD พร้อมรูปสภาพทาง LINE @buyhub เพื่อประเมินก่อนนัดตรวจ',
  },
};

export const BLOG_META_OVERRIDES: Record<string, SeoMetaOverride> = {
  'iphone-icloud-before-selling': {
    title: 'iPhone ติด iCloud ขายได้ไหม? เช็ก Find My ก่อนขาย',
    description:
      'ยังติด Apple ID หรือ Find My อยู่ขายได้ไหม? เช็ก Activation Lock วิธี Sign Out และล้างข้อมูลก่อนขาย iPhone อย่างปลอดภัย พร้อมเงื่อนไขการรับซื้อ',
  },
};

export const REPAIR_META_OVERRIDES: Record<string, SeoMetaOverride> = {
  '/ซ่อม/คอม-โน้ตบุ๊ก-อุบล/': {
    title: 'ซ่อมคอม โน้ตบุ๊ก อุบล | เปิดไม่ติด จอดำ เครื่องช้า',
    description: 'แจ้งรุ่นคอมพิวเตอร์หรือโน้ตบุ๊ก อาการตอนเปิดเครื่อง ไฟสถานะ และข้อความผิดพลาดให้ร้านอำพล อุบลราชธานี ตรวจสอบเบื้องต้นก่อนนำเครื่องมา',
  },
  '/ซ่อม/มือถือ-iphone-ipad-อุบล/': {
    title: 'ซ่อมมือถือ iPhone iPad อุบล | จอแตก ทัชไม่ได้ ชาร์จไม่เข้า',
    description: 'ติดต่อร้านอำพล อุบลราชธานี แจ้งรุ่นมือถือ iPhone หรือ iPad พร้อมรูปจอ อาการทัชหรือการชาร์จ เพื่อสอบถามขั้นตอนตรวจและอะไหล่ก่อนเดินทาง',
  },
};
