# 格里芬家 · 31 Spooner Street

[在线漫游](https://anchen0823.github.io/31-Spooner-Street/) · [下载 Blender 工程](https://github.com/Anchen0823/31-Spooner-Street/raw/main/GriffinHouse.blend)

《恶搞之家》圆蛤镇斯普纳街 31 号的非官方 3D 场景。沿石子路走到红门前，开门后正对楼梯，右手边是客厅，左手边是厨房。可以从车库进入厨房，也可以从纱窗廊穿过客厅去弹钢琴。

![格里芬家日间外观](preview/house.png)

## 和家人一起走

默认操控斯图伊。客厅里有皮特，厨房里有露易丝，克里斯在钢琴房，梅格在楼上。出门前可以在小路上和布莱恩聊天，邀请他一起走。如果换成其他家人，斯图伊就在婴儿房。

![格里芬一家在红门前](preview/family.png)

## 怎么逛

- 首页和选角时移动鼠标不会转动镜头，首页可用滚轮缩放。点击头像选定角色后直接进入前院，也可以点「开始漫游」使用当前角色。
- 按 C 或点头像可在六位家人之间切换。按 V 切换第一、第三人称。第三人称在狭窄位置会自动拉近镜头。
- 电脑上用 WASD 或方向键行走，按住 Shift 快走。进入漫游后直接移动鼠标转头，上推抬头，下移低头。按 Esc 释放鼠标，点击画面继续。浏览器不允许锁定鼠标时，在画布范围内移动鼠标也能转头，Q 和 R 可辅助左右转向。
- 触屏上用左下摇杆移动，在画面空白处滑动转头，外观模式支持双指缩放。
- 靠近并面向家人或物件，按 E 或点黄色按钮操作。M 打开地图。地图、对话和选角会自动释放鼠标。按 Esc 关闭弹窗，点「外观」返回院外。
- 对话中选择「一起走」邀请一位家人同行。再次交谈可结束同行，切换人物或用地图传送也会结束同行。
- 17 处场景互动包括七扇门、门铃、打字机、信箱旗、旅行车喇叭、电视、咖啡机、钢琴、吊铃、床头灯和录像带柜。按右上角的太阳可以看夜景。

| 一楼客厅 | 前院同行 |
| --- | --- |
| ![粉色沙发和音响](preview/lounge.png) | ![斯图伊和布莱恩](preview/play.png) |

## 本期范围与参考

格里芬家的前后院、车库、纱窗廊和两层住宅均可漫游。参照建筑图册的立面、剖面和室内空景，重做了纱窗、老虎窗、楼梯栏杆、沙发和椭圆地毯。音响上方是三幅孩子的画像。厨房增加了褶皱窗帘、微波炉和餐桌布，婴儿房有行星图案的被子、玩具柜和小消防车。网页版从窗内能看到街景，乔家、Q 哥家和另外四栋住宅只做了外景，地下室未开放。

六位角色保留了原关节结构，按设定图调整五官轮廓、头发、手和衣鞋。六人合计约 35.1 万个三角面。

- [圆蛤镇背景](https://en.wikipedia.org/wiki/Quahog_(Family_Guy))、[住宅外景与房间参考](https://tangyhouse.com/family-guy-house-layout/)、[正面构图参考](https://www.deviantart.com/j0j0999ozman/art/The-Griffin-House-Background-1155597517)用于核对黄色挂板、深色双坡屋顶、两扇老虎窗、红门、车库与纱窗廊。
- [客厅背景](https://www.reddit.com/r/zoombackgrounds/comments/p4l3qx/family_guy_living_room/)、[钢琴位置](https://www.reddit.com/r/familyguy/comments/swz52e/the_sheet_music_on_lois_piano_in_the_opening/)、[分房间资料](https://homebriefings.com/family-guy-house-layout/)用于对照沙发、电视、餐桌、钢琴与卧室陈设。
- [住宅平面参考](https://alternativemindset.net/a-look-inside-the-family-guy-house-layout/)与[观众整理的布局图](https://www.reddit.com/r/familyguy/comments/1ffocxf/a_cool_layout_plan_of_the_griffins_home_i_found/)用于连接各房间。剧中视角与不同资料存在出入。楼梯、浴室、后门和部分走廊按可通行空间调整，尺寸为建模估算。
- 角色造型参考 Frazier Moore 的《Inside Family Guy: An Illustrated History》中的[六张设定图](https://alextoons.com/blog/2021/12/17/inside-family-guy-pt2)与[新旧造型对照](https://alextoons.com/blog/2022/3/11/inside-family-guy-pt16)。三维模型按画集图稿重新建模，保留了夸张的身体比例。对话为本项目编写。未打包原图或剧集音视频。页面音效使用 Web Audio 合成。作品与原作权利方无隶属关系。

## 在 Blender 中浏览

使用 Blender 4.5 LTS 打开 `GriffinHouse.blend`。时间轴第 1 至 8 帧绑定了外观、客厅、厨房、钢琴房、婴儿房、主卧、克里斯和梅格房间的相机。第 9 帧是全家福。按小键盘 0 进出相机视角，按 F12 可渲染当前构图。交互和行走在网页版运行。

场景以米为单位，Z 向上，正门在原点，向 +Y 进屋。集合按用途拆分。L_ 为一层，U_ 为二层，Y_ 为场地，Act_ 为交互部件。住宅、屋顶、车库、纱窗廊和汽车可以单独隐藏。Cast 集合下，每名角色由 Actor_ 空物体控制整身，Joint_ 控制颈、肩、髋等关节。使用分件旋转实现网页步行动画。

## 本地运行与修改

仓库包含构建好的网页资源，普通浏览无需 npm。用支持 WebGL 2 和 DecompressionStream 的新版浏览器访问本地服务器。

```sh
python -m http.server 8000 --bind 127.0.0.1
```

打开 [本地页面](http://127.0.0.1:8000/)。也可以运行 `python model/offline.py` 生成可直接打开的 `output/GriffinHouse.html`。

修改网页逻辑后，在仓库根目录运行以下命令。测试覆盖房门开关、上下楼、房间连通性、互动点可达性、角色关节、鼠标锁定和触屏手势。

```sh
npm ci
npm run build
npm test
```

如在 Blender 内手动改过模型，先另存副本，保留集合名、Actor_ 和 Joint_ 层级、交互件和场景的 tour_metadata 自定义属性。可用下列命令从副本更新网页模型。导出器读取网格、物体变换、材质的漫反射色及集合，复杂着色节点不会随之导出。改变户型时须同步修改碰撞盒、门轴、传送点及相关测试。

```sh
blender -b MyHouse.blend --python-exit-code 2 -P model/export_scene.py
```

如要从程序化源文件重建整套住宅，修改 `model/house.py`、`down.py`、`upper.py`、`yard.py`、`detail.py`、`portraits.py`、`neighbours.py` 以及角色脚本 `parents.py`、`kids.py`、`pals.py`、`cast.py` 后再运行下列命令。**该命令会覆盖根目录的 GriffinHouse.blend 和 web 下的模型数据。**

```sh
blender -b --factory-startup --python-exit-code 2 -P model/build.py
```

网页使用 [Three.js](web/THREE-LICENSE.txt) 加载按集合合并的压缩 GLB。GitHub Pages 发布 main 分支的根目录。
