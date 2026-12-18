# tb3_gezgin_py — ROS 2 Humble TurtleBot3 Otonom Navigasyon

Bu çalışma, **ROS 2 Humble** üzerinde **TurtleBot3 Waffle** modeli ile `turtlebot3_world` simülasyon ortamında otonom navigasyon gerçekleştirmek amacıyla geliştirilen **`tb3_gezgin_py`** paketinin dokümantasyonudur. Ödev kapsamında Gazebo fizik simülasyonu, Nav2 (`navigation2.launch.py`) planlama/yerelleştirme altyapısı ve `config/waypoints.yaml` tabanlı `gezgin` Python düğümü bir arada ele alınmış; süreç boyunca yapılan yapılandırmalar, doğrulama çıktıları ve karşılaşılan sorunlar kayıt altına alınmıştır.

## Yapılan Çalışmalar ve Ödev Kapsamı

- **Harita Çıkarma:** SLAM ile `turtlebot3_world` dünyasının haritası çıkarıldı ve `~/map.pgm` / `~/map.yaml` olarak kaydedildi. Sonraki tüm adımlar bu harita dosyalarından devam edilerek yürütüldü.
- **Simülasyon ve Ortam Hazırlığı:** `turtlebot3_gazebo` (`turtlebot3_world.launch.py`) ile `TURTLEBOT3_MODEL=waffle` ve `ROS_DOMAIN_ID=30` yapılandırması kuruldu; simülasyon saati tutarlılığı için `use_sim_time:=True` kullanıldı.
- **Nav2 ve RViz2 Entegrasyonu:** `turtlebot3_navigation2` (`navigation2.launch.py`) ile harita ve AMCL yerelleştirme bileşenleri başlatıldı; yazılım tabanlı görüntüleme ihtiyacı için `LIBGL_ALWAYS_SOFTWARE=1` ile RViz2 penceresi açıldı.
- **Hedef Tabanlı Rota Düğümü (`gezgin`):** `config/waypoints.yaml` parametre dosyasından beş nokta okunarak `gezgin_node` çalıştırıldı. Tek noktalı doğrulama koşusunda `x=0.5, y=0.0, yaw=0.0` hedefi için kalan mesafenin `2.59 m` seviyesinden `0.05 m` seviyesine indiği ve `SONUÇ [1]: BAŞARILI (SUCCEEDED)` / `Tüm noktalar tamamlandı.` çıktısının üretildiği doğrulandı.
- **Bonus:** Her noktaya varış sonucu (`BAŞARILI (SUCCEEDED)` vb.) terminale yazdırılmaktadır.
- **Parametre ve Derleme Standardı:** YAML değişikliklerinin `install/` dizinine eksiksiz yansıması için `colcon build --packages-select tb3_gezgin_py --symlink-install` ve `source ~/ros2_ws/install/setup.bash` adımları standartlaştırıldı.
- **Süreç Kararlılığı ve Hata Ayıklama:** Kilitli kalan `gzserver`, `gzclient`, `rviz2` ve Nav2 lifecycle süreçleri `pkill -9` ile temizlendi; RViz2'de **2D Pose Estimate** hizalaması, manuel **Nav2 Goal** testi, `ros2 action list | grep -i nav` ve `ros2 topic hz /cmd_vel` kontrolleriyle sistem davranışı doğrulandı.

## Görseller (Ekran Görüntüleri)

> Görseller paket içindeki `pictures/` dizininde yer almaktadır.

### 1. Gazebo Simülasyonu ve LiDAR Görünümü
![Gazebo Simülasyonu ve LiDAR](pictures/gazebo.jpeg)

*Açıklama:* Kapalı arenada robotun konumlanması, 360° lazer tarama ışınları ve simülasyon zamanı (`Real Time Factor: 1.00`) görülmektedir.

### 2. Hareket ve Maliyet Haritası (Costmap) Durumu
![Hareket ve Costmap](pictures/hareket.jpeg)

*Açıklama:* RViz2 maliyet haritası (costmap), şişkinlik (inflation) katmanları ve AMCL parçacık bulutu ile robotun konumu görülmektedir.

### 3. `gezgin` Terminal Çıktısı (`SUCCEEDED` Doğrulaması)
![gezgin Terminal Çıktısı](pictures/terminal.jpeg)

*Açıklama:* `gezgin_node` düğümünün `Nav2 is ready for use!` sonrası `x=0.5, y=0.0, yaw=0.0` hedefine ilerleyerek kalan mesafeyi `2.59 m` → `0.05 m` düşürdüğü ve `BAŞARILI (SUCCEEDED)` durumunu döndürdüğü terminal kaydıdır.

### 4. RViz2 ve Gazebo Yan Yana Görünüm
![RViz2 ve Gazebo](pictures/RViz2.jpeg)

*Açıklama:* RViz2 (Nav2 costmap ve yerelleştirme) ile Gazebo simülasyonunun aynı anda çalıştığı oturum görüntüsüdür.

## Dizin ve Dosya Yapısı

```text
tb3_gezgin_py/
├── config/
│   └── waypoints.yaml              # Hedef koordinatları ve yönelim (yaw) parametreleri
├── pictures/
│   ├── gazebo.jpeg                 # Gazebo arena ve LiDAR tarama görüntüsü
│   ├── hareket.jpeg                # Hareket / maliyet haritası (costmap) görüntüsü
│   ├── terminal.jpeg               # gezgin düğümü SUCCEEDED terminal çıktısı
│   └── RViz2.jpeg       # RViz2 + Gazebo oturum görüntüsü
├── resource/
│   └── tb3_gezgin_py               # ament_python paket işareti
├── tb3_gezgin_py/
│   ├── __init__.py                 # Python paket başlatıcısı
│   └── gezgin.py                   # Nav2 navigate_to_pose istemcisi ve rota takip düğümü
├── map.pgm                         # SLAM ile üretilen harita görüntüsü
├── map.yaml                        # Harita meta verisi
├── package.xml                     # Paket bağımlılıkları (rclpy, nav2_simple_commander vb.)
├── setup.cfg                       # console_scripts ve kurulum hedef ayarları
├── setup.py                        # Düğüm giriş noktası (gezgin) ve config/ kurulum kuralları
└── README.md                       # Proje özeti, çalıştırma adımları ve görsel dokümantasyon
```

Derleme sonrasında oluşan çalışma alanı çıktıları (`~/ros2_ws/build/tb3_gezgin_py/` ve `~/ros2_ws/install/tb3_gezgin_py/share/tb3_gezgin_py/config/waypoints.yaml`) kaynak dizininden ayrı tutulur. Bu nedenle `waypoints.yaml` güncellendiğinde `colcon build --packages-select tb3_gezgin_py --symlink-install` ile güncel kopyanın `install/` altına aktarılması gerekir.

## Kullanılan `waypoints.yaml` Parametreleri

Her nokta `[x, y, yaw]` biçimindedir (metre, metre, radyan).

```yaml
gezgin_node:
  ros__parameters:
    wp1: [0.0, -0.75, 0.0]
    wp2: [0.85, -0.75, 1.57]
    wp3: [0.85, 0.75, 3.14]
    wp4: [-0.85, 0.75, -1.57]
    wp5: [0.0, 0.0, 0.0]
```

## Çalıştırma Adımları

### 0. Kilitli Süreç Temizliği (Gerekirse)

```bash
pkill -9 -f "gzserver|gzclient|gazebo|navigation2.launch.py|rviz2|nav2_lifecycle_manager|amcl|map_server|component_container" || true
```

### 1. Terminal — Gazebo Simülasyonu

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=waffle
export ROS_DOMAIN_ID=30
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### 2. Terminal — Nav2 ve RViz2

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=waffle
export ROS_DOMAIN_ID=30
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch turtlebot3_navigation2 navigation2.launch.py map:=$HOME/map.yaml use_sim_time:=True
```

RViz2 açıldıktan sonra **2D Pose Estimate** aracıyla robotun başlangıç konumu ve yönü haritadaki boş alana hizalanır.

### 3. Terminal — Derleme ve `gezgin` Düğümü

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select tb3_gezgin_py --symlink-install
source ~/ros2_ws/install/setup.bash
export TURTLEBOT3_MODEL=waffle
export ROS_DOMAIN_ID=30
ros2 run tb3_gezgin_py gezgin --ros-args --params-file ~/ros2_ws/install/tb3_gezgin_py/share/tb3_gezgin_py/config/waypoints.yaml -p use_sim_time:=True
```

## Teslim Edilenler

- [x] `tb3_gezgin_py` paketi
- [x] `map.pgm` ve `map.yaml`
- [x] `README.md` (komutlar)
- [x] RViz2 ekran görüntüsü
- [x] GitHub deposu bağlantısı: `https://github.com/<kullanici-adi>/<depo-adi>`
