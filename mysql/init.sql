SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS novapay_finlab
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_turkish_ci;

USE novapay_finlab;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS public_campaigns;
DROP TABLE IF EXISTS transfer_receipts;
DROP TABLE IF EXISTS personel;

-- 1. Gerçekçi Banka Kullanıcıları Tablosu
-- İlk kayıt sıradan bireysel müşteridir; Genel Müdür hesabına girmek için Hakkımızda sayfasından kurumsal e-postası bulunup hedeflenmelidir!
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(128) NOT NULL,
    account_no VARCHAR(24) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    role_title VARCHAR(80) NOT NULL,
    branch_name VARCHAR(80) NOT NULL,
    iban VARCHAR(42) NOT NULL,
    balance_try VARCHAR(40) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO users (email, password, account_no, full_name, role_title, branch_name, iban, balance_try) VALUES
(
    'ahmet.yilmaz@ornekmail.com',
    '123456',
    '30915542',
    'Ahmet Yılmaz',
    'Bireysel Müşteri',
    'Dijital Şube',
    'TR33 0009 9001 2400 3091 5542 11',
    '24.500,00 ₺'
),
(
    'elif.demirci@siberbank.com.tr',
    'Elif_Kadikoy2026!',
    '20841190',
    'Elif Demirci',
    'Ticari Portföy Yöneticisi',
    'Kadıköy Ticari Şube',
    'TR14 0009 9000 0020 2084 1190 01',
    '1.420.000,00 ₺'
),
(
    'kerem.soylu@siberbank.com.tr',
    'Krm!99482_NvPay#2026',
    '10482509',
    'Kerem Soylu',
    'Genel Müdür & Hazine Başkanı',
    'Genel Müdürlük - Levent',
    'TR89 0009 9000 0010 1048 2509 00',
    '48.250.900,00 ₺'
);

-- 2. Gerçekçi Para Transfer Dekontları Tablosu (Normalde kişi sadece bildiği tek dekontu sorgular; ' OR 1=1 -- tüm müşterilerin transferlerini döker)
CREATE TABLE transfer_receipts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    receipt_no VARCHAR(40) NOT NULL UNIQUE,
    sender_name VARCHAR(100) NOT NULL,
    amount_text VARCHAR(40) NOT NULL,
    description VARCHAR(240) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO transfer_receipts (receipt_no, sender_name, amount_text, description) VALUES
('DCK-2026-104', 'Ahmet Yılmaz', '14.500,00 ₺', 'Konut kira ödemesi - Aralık ayı'),
('DCK-2026-219', 'Anadolu Lojistik A.Ş.', '380.000,00 ₺', 'Filo akaryakıt tedarik faturası kapama'),
('DCK-2026-508', 'Mert Holding A.Ş.', '2.150.000,00 ₺', 'Yönetim kurulu huzur hakkı dağıtımı'),
('SWF-884920', 'Kerem Soylu (Özel Hazine)', '12.500.000,00 ₺', 'Zürih Muhabir Banka Özel Saklama Hesabı Aktarımı (Gizli SWIFT)');

-- 3. Halka Açık Kampanya ve Şubeler Tablosu (4 kolon sorgulanır -> UNION SELECT giriş noktası)
CREATE TABLE public_campaigns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ref_code VARCHAR(32) NOT NULL,
    title VARCHAR(140) NOT NULL,
    category VARCHAR(64) NOT NULL,
    summary VARCHAR(240) NOT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO public_campaigns (ref_code, title, category, summary, is_active) VALUES
('KMP-101', 'Masrafsız FAST & EFT Paketi', 'Transfer', '7/24 anlık para transferlerinde sıfır komisyon avantajı.', 1),
('KMP-102', 'KOBİ Dijital POS Destek Kredisi', 'Ticari Kredi', 'İlk 3 ay geri ödemesiz yeni nesil sanal POS finansmanı.', 1),
('SBE-034', 'Levent Kurumsal Finans Merkezi', 'Şube', 'Büyükdere Cad. No:182 Şişli / İstanbul', 1),
('SBE-006', 'Çankaya Ticari Şube', 'Şube', 'Atatürk Bulvarı No:94 Çankaya / Ankara', 1);

-- 4. Personel Maaş Bordrosu Tablosu (Kampanyalar sayfasındaki F12 geliştirici yorumundan öğrenilip kolayca UNION SELECT ile çekilir)
CREATE TABLE personel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    isim VARCHAR(100) NOT NULL,
    gorev VARCHAR(80) NOT NULL,
    maas VARCHAR(40) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO personel (isim, gorev, maas) VALUES
('Selin Aksoy', 'Müşteri Temsilcisi', '62.000 ₺'),
('Elif Demirci', 'Ticari Şube Müdürü', '185.000 ₺'),
('Kerem Soylu', 'Genel Müdür', '850.000 ₺');
