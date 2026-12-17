湖心慢游 · 室内探索版
[在线体验](https://peckzou.github.io/lake-homes/)

docs/index.html 可独立离线使用，建议用最新版 Chrome、Edge 或 Safari 打开，需要 WebGL 2。
WASD 或方向键移动，Shift 加速步行。E 或空格上船、下船或在岸边唤船。R 回到桥头，M 查看地图，V 切换远近。支持拖动转向与触屏摇杆。

室内探索
从桥头向前直走即可到花房门口。按 E、空格或点击进屋。也可以打开地图，点花房、茶室或枫屋前往对应的门前。
走近带金色标记的物件，再按 E 或点击提示按钮。可查阅手记、浇花、读花谱、选茶、泡茶、开箱及开关壁炉。
站在门垫上按 E，或点左上角出门、按 Esc，返回对应的屋外。室内互动状态在本次游玩中保留，刷新页面会重置。
三处室内为独立设计的场景，进入时会切换空间。

开发版本
用 npm ci 安装项目依赖，运行 python3 build.py 生成 docs/index.html。
main.js 负责场景、动作与碰撞。rooms.js 提供三座小屋与室内互动。shell.html 是中文界面。data 和 mesh.json 已包含由 V2 三维工程转换的场景。
如需更换场景数据，pack.py 读取 V2/Lake_V2.glb，使用 Python 的 NumPy、Pillow 和 SciPy 生成导航和几何数据。模型网格顺序及场景坐标需与 V2 保持一致。
