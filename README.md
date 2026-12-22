# 格里芬家 · 31 Spooner Street

[在线漫游](https://anchen0823.github.io/31-Spooner-Street/) · [下载 Blender 工程](https://github.com/Anchen0823/31-Spooner-Street/raw/main/GriffinHouse.blend)

《恶搞之家》原格镇斯普纳街 31 号的非官方 3D 场景。沿石板路走到红门前，开门后正对楼梯，右手边是客厅，左手边是厨房。可以从车库进入厨房，也可以从纱窗廊穿过客厅去弹钢琴。

![格里芬家日间外观](preview/house.png)

## 怎么逛

- 外观模式下拖动镜头，用滚轮或双指缩放。点「开始漫游」进入前院。
- 电脑用 WASD 或方向键移动，Shift 快走，拖动环视，Q 和 R 左右转头。手机用左下摇杆移动，在画面空白处拖动转头。
- 靠近并面向物件，按 E 或点黄色按钮进行操作。M 打开房间地图，Esc 关闭地图或回到外观。
- 一共 15 处互动。七扇门、信箱旗、旅行车喇叭、电视、咖啡机、钢琴、吊铃、床头灯和录像带柜。按右上角的太阳可以看夜景。

| 一楼客厅 | 二楼婴儿房 |
| --- | --- |
| ![粉色沙发和音响](preview/lounge.png) | ![婴儿床和旋转吊铃](preview/nursery.png) |

## 本期范围与参考

本期开放格里芬家的前后院、车库、纱窗廊和两层住宅。采用第一人称漫游，场景中没有人物。原格镇远景用于衬托街区，其他住宅与地下室未开放。

- [原格镇背景](https://en.wikipedia.org/wiki/Quahog_(Family_Guy))、[住宅外景与房间参考](https://tangyhouse.com/family-guy-house-layout/)、[正面构图参考](https://www.deviantart.com/j0j0999ozman/art/The-Griffin-House-Background-1155597517)用于核对黄色挂板、深色双坡屋顶、两扇老虎窗、红门、车库与纱窗廊。
- [客厅背景](https://www.reddit.com/r/zoombackgrounds/comments/p4l3qx/family_guy_living_room/)、[钢琴位置](https://www.reddit.com/r/familyguy/comments/swz52e/the_sheet_music_on_lois_piano_in_the_opening/)、[分房间资料](https://homebriefings.com/family-guy-house-layout/)用于对照沙发、电视、餐桌、钢琴与卧室陈设。
- [住宅平面参考](https://alternativemindset.net/a-look-inside-the-family-guy-house-layout/)与[观众整理的布局图](https://www.reddit.com/r/familyguy/comments/1ffocxf/a_cool_layout_plan_of_the_griffins_home_i_found/)用于连接各房间。剧中视角与不同资料存在出入。楼梯、浴室、后门和部分走廊按可通行空间调整，尺寸为建模估算。
- 模型由几何体与纯色材质构成。参考图、剧集音视频及人物素材均未打包。页面音效使用 Web Audio 合成。作品与原作权利方无隶属关系。

## 在 Blender 中浏览

使用 Blender 4.5 LTS 打开 `GriffinHouse.blend`。时间轴第 1 至 8 帧绑定了外观、客厅、厨房、钢琴房、婴儿房、主卧、克里斯和梅格房间的相机。按小键盘 0 进出相机视角，按 F12 可渲染当前构图。交互和行走在网页版运行。

场景以米为单位，Z 向上，正门在原点，向 +Y 进屋。集合按用途拆分。L_ 为一层，U_ 为二层，Y_ 为场地，Act_ 为交互部件。住宅、屋顶、车库、纱窗廊和汽车可以单独隐藏。

## 本地运行与修改

仓库包含构建好的网页资源，普通浏览无需 npm。用支持 WebGL 2 和 DecompressionStream 的新版浏览器访问本地服务器。

```sh
python -m http.server 8000 --bind 127.0.0.1
```

打开 [本地页面](http://127.0.0.1:8000/)。也可以运行 `python model/offline.py` 生成可直接打开的 `output/GriffinHouse.html`。

修改网页逻辑后，在仓库根目录运行以下命令。测试覆盖房门开关、上下楼、房间连通性和互动点可达性。

```sh
npm ci
npm run build
npm test
```

如在 Blender 内手动改过模型，先另存副本，保留集合名、交互件和场景的 tour_metadata 自定义属性。可用下列命令从副本更新网页模型。导出器读取网格、物体变换、材质的漫反射色及集合，复杂着色节点不会随之导出。改变户型时须同步修改碰撞盒、门轴、传送点及相关测试。

```sh
blender -b MyHouse.blend --python-exit-code 2 -P model/export_scene.py
```

如要从程序化源文件重建整套住宅，修改 `model/house.py`、`down.py`、`upper.py` 与 `yard.py` 后再运行下列命令。**该命令会覆盖根目录的 GriffinHouse.blend 和 web 下的模型数据。**

```sh
blender -b --factory-startup --python-exit-code 2 -P model/build.py
```

网页使用 [Three.js](web/THREE-LICENSE.txt) 加载按集合合并的压缩 GLB。GitHub Pages 发布 main 分支的根目录。
