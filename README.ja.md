# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **日本語**

**Autodesk Fusion のすべてのデザインを自分のディスクにバックアップし、Autodesk アカウントに依存しない
コピーを手元に残せます。** Fusion アーカイブ（`.f3d`）、STEP、スケッチ DXF、図面 PDF、プレビュー、
そして Fusion なしで閲覧できるカタログ。

**[Zoltan3D](https://zoltan3d.fr)** 製、無料のオープンソース（GPL-3.0）。
**Autodesk とは無関係であり、Autodesk の承認やサポートを受けたものではありません。** Autodesk および
Fusion は Autodesk, Inc. の商標です。

[![ダウンロード](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Download&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi で支援](https://img.shields.io/badge/Support-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Donate-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="Fusion 内の Fusion Lifeboat パネル：一覧作成と選択">
  <img src="docs/images/window-catalog.png" width="470" alt="カタログ：バックアップした各デザインとそのプレビュー。Fusion なしで閲覧可能">
</p>

> ♥ **Fusion Lifeboat は無料です。** 作業を守れたなら、**[Ko-fi](https://ko-fi.com/zoltan3d)** または
> **[PayPal](https://paypal.me/Zoltan3D)** で開発を支援していただけます。ありがとうございます！

> **状態：ベータ版。** Windows 対応。macOS は**未検証のベータ版**です（下記参照）。1,000 件以上のデザインがあるアカウントで実際に使われています。
> [始める前に](#始める前に)を一度お読みください。バックアップ中の Fusion はフリーズしたように見えますが、
> それは正常です。

> [!CAUTION]
> **📧 リンクされたデザインを含むデザインでは、Autodesk からメールが届きます。これは正常な動作で、不具合でも
> 迷惑メールでもなく、避けることはできません。**
>
> 単純なデザインではメールは届きません。しかし、
> **ほかのデザインを使用するデザイン**（リンクされた部品、治具、機械）では、Autodesk がクラウドで `.f3z` を
> 準備し、**1 件ごとにメールを送信します**。1,100 ファイルのアカウントで約 50 通、アセンブリが中心の場合や
> 古いバージョンも残す場合は数百通になる可能性があります。Fusion Lifeboat からこのメールを止めることは
> できません。そのため、ほかのデータを先に保存して件数を表示し、**.f3z ファイルを取得** を押すまで開始しません。
> ファイルは自動的にバックアップに届きます。メールは届くままにして、**最後にまとめて削除**してください
> （たとえば Gmail では 1 つのスレッドにまとまります）。まったく表示したくない場合は、次の条件でフィルターを
> 作成してください：`from:noreply@autodesk.com "is ready to be downloaded"`（Gmail の構文）。
>
> **Autodesk がファイルを準備している間、Fusion 自身の「Job Status」ウィンドウも開きます。** これも Fusion
> Lifeboat から防ぐことはできません。閉じても構いません。バックアップは続きます。

> ⚠️ **macOS：まだ検証されていません。** Mac 版は、Mac 上の実際の Fusion で動かしたことがありません。確認済み
> なのは、Fusion のない自動テスト用 Mac でのウィンドウと測定機能だけです。まず少数のデザインで試し、
> [結果をお知らせください](https://github.com/Zoltan3D/fusion-lifeboat/issues/1)。テスター募集中です！
> ガイド：[docs/MACOS.md](docs/MACOS.md)（英語）

スクリーンショットは英語版ですが、Fusion が日本語ならアドインも日本語で表示されます。

## なぜ新しいバックアップ用アドインなのか？

Fusion 用のエクスポーターはほかにもあり、Fusion Lifeboat もその 1 つ
（[fusion-export](https://github.com/nofuturekid/fusion-export)、下記参照）をもとにしています。しかし、
1,000 件以上のデザインと 11,000 件以上のバージョンがあるアカウントで本当に必要になったとき、試したものは
役に立ちませんでした：

- **開発が止まっているもの**や更新されていないものがあり、現在の Fusion では動きません。
- **一度にすべてを書き出そうとするもの**は、Fusion がデザインを次々に開くうちにメモリが増え続け、PC の
  メモリが足りなくなり、Fusion（ときには Windows も）がフリーズまたはクラッシュします。何が保存された
  かわからないまま、最初からやり直しです。
- **何が起きているかを教えてくれません**：書き出し中の Fusion はフリーズするため、処理中なのか停止した
  のか区別できません。

Fusion Lifeboat はまさにこのために作られました。1 ファイルずつバックグラウンドで処理し、クラッシュしても
残る記録、メモリとディスクの保護、Fusion の外で進行状況を表示し続けるウィンドウ、そして Fusion や
Autodesk アカウントなしで閲覧できるバックアップを備えています。

## できること

デザインは Autodesk のクラウドにあります。サブスクリプションの終了、ライセンスの変更、アカウントの閉鎖が
あれば、長年の作業にアクセスできなくなるおそれがあります。Fusion はデザインを 1 つずつ書き出せますが、
Fusion Lifeboat は使い慣れたフォルダー構成のまま**すべて**を書き出し、見ていなくても何時間でも動き続けます：

- **まず一覧を作成**：書き出す前に、すべてのハブ、プロジェクト、フォルダーとそのデザイン数・バージョン数を
  表示します。必要なものにチェックを入れ、プロジェクトごとに残すバージョン数を選べます。
- **1 ファイルずつ**：バックグラウンドで開き、書き出し、閉じ、メモリを解放して次のファイルへ。完了した
  ものは完了のまま。再実行では新しいものだけを書き出します。
- **Fusion のクラッシュに強い**：記録が各ファイルの状態を把握しています。クラッシュ後は自動で再開し、
  Fusion を 2 回クラッシュさせたファイルは脇に置かれます。ある形式で Fusion が止まっても、ほかの形式は
  保持されます。
- **PC を見守る**：Fusion のメモリ使用量が多すぎるときやディスクが一杯になりそうなときは一時停止し、
  対処方法を表示します。
- **Fusion の外で進行を確認**：Fusion が処理中でも小さなウィンドウが進行状況を表示し続け、そのカタログで
  バックアップをプレビューの一覧として見られます。

## インストール

1. [最新リリース](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)から
   **`FusionLifeboat-x.y.z.zip`** をダウンロードします（緑の「Code > Download ZIP」ボタンは使わないで
   ください。フォルダーが 1 階層余分にできます）。
   **zip は Windows と macOS 共通です。**
2. 展開すると **`FusionLifeboat`** というフォルダーができます。
3. そのフォルダーを Fusion のアドインフォルダーに移動します。エクスプローラーのアドレスバーに次を
   貼り付けてください：`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   Mac（未検証ベータ）：Finder で **移動 > フォルダへ移動...** を開き、次を貼り付けます：
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. Fusion で **ユーティリティ > アドイン > スクリプトとアドイン** を開き、**アドイン** タブで
   **FusionLifeboat** を選んで **実行** をクリックします（毎回使うなら *起動時に実行* にチェック）。

以後、**ユーティリティ > アドイン** に **Fusion Lifeboat** ボタンが表示され、パネルを開けます。

**更新：** 新しいバージョンが出るとアドインが知らせ、自分でインストールできます。手動の場合は
`FusionLifeboat` フォルダーを置き換え、アドインを停止して再実行（または Fusion を再起動）します。設定と
バックアップはそのまま残ります。

動作環境：Windows 10 または 11（macOS は未検証ベータ）、最新の Fusion（通常版または Insider）、バックアップ先ディスクの十分な
空き容量。

**言語：** 英語、フランス語、ドイツ語、イタリア語、スペイン語、ポルトガル語（ブラジル）、日本語。パネルと
ウィンドウは Fusion の言語に合わせて表示され、パネル上部のメニュー（*設定* にもあります）で変更できます。

## 始める前に

- 大きなデザインを開いて書き出す間、**Fusion は数秒から数分フリーズしたように見えます**。ウィンドウも
  パネルも動かなくなり、Windows が「応答なし」と表示することもありますが、処理は続いています。
  **Fusion Lifeboat ウィンドウ**（Fusion の外）が、何をしているか、まだプロセッサーを使っているかを
  表示し続けます。
- **バックアップ中は Fusion で作業しないでください**。ほかのプログラムは使えます。
- **Fusion のメモリは**デザインを開くたびに**増え**、再起動しないと解放されません。多くなりすぎると
  バックアップはファイル間で止まって Fusion の再起動を求め、その後は自動で続行します。
- クラウド上のデザインは**一切変更されません**。各デザインは保存せずに閉じられます。

## 使い方

1. **保存先フォルダー**：バックアップの保存先（空き容量の多いローカルディスク）。
2. **一覧を作成**：すべてのハブ、プロジェクト、フォルダーと、そのデザイン数・図面数・バージョン数を
   表示します。何も開かず、ダウンロードもしません。
3. バックアップするものに**チェック**を入れます。全プロジェクトで残すバージョン数（*最新のみ*、
   *最新 N 件*、*全バージョン*）を選び、ツリーでプロジェクトごとに変更できます。

   <img src="docs/images/panel-selection.png" width="420" alt="プロジェクトごとのバージョン設定がある選択ツリー">

4. **書き出す内容**：*完全バックアップ*（アーカイブ、STEP、スケッチ、図面 PDF、アップロードファイル）
   または任意の形式の組み合わせ。
5. **バックアップ開始**。一時停止、再開、停止はパネル上部に常に表示されます。**S M L XL** ボタンで
   パネルを大きくできます。

完了すると、**問題**の一覧に保存できなかったファイルが表示され、それぞれ**再試行**と**スキップ**が
できます：

<img src="docs/images/panel-problems.png" width="420" alt="再試行とスキップがある問題の一覧">

- **失敗**：Fusion がエラーを報告しました（多くは破損したデザイン）。後で*再試行*するか、Fusion で開いて
  確認してください。
- **隔離**：開く途中で Fusion が 2 回クラッシュしたため、バックアップを続けられるよう脇に置かれました。
- **部分的**：ある形式（たとえば終わらない STEP）の書き出し中に Fusion が停止した（または閉じた）もの。
  書き出し済みの形式は保持されます。
- **スキップ**：今後書き出しません。*スキップを取り消す*で元に戻せます。

### Fusion がクラッシュまたはフリーズした場合

Fusion を再起動してください。約 20 秒後にパネルが 60 秒のカウントダウン付きで開き、バックアップが続行
します（**再開しない**で取り消し）。あるデザインで Fusion が非常に長く処理を続け（10 分経つとウィンドウが
知らせます）、メモリも増え続ける場合は、タスクマネージャーで Fusion を閉じても安全です。書き出し済みの
分は保持され、バックアップは次のファイルに進みます。

## 得られるもの

すべてのデザインと図面に、データパネルと同じ構成で専用のフォルダーが作られます：

```
<保存先>/<ハブ>/<プロジェクト>/<フォルダー>/
    Bracket/
        Bracket.f3d             （外部参照がある場合は Bracket.f3z）
        Bracket.step
        Sketches/               スケッチごとに 1 つの DXF
        Versions/v11/           古いバージョン（残す場合）：Bracket v11.f3d、...
    組立図/
        組立図.pdf
    説明書.pdf                  アップロードしたファイル（そのまま）
```

| 形式 | 得られるもの |
|---|---|
| Fusion アーカイブ | `名前.f3d`（外部参照があれば `名前.f3z`）：タイムライン、スケッチ、パラメーターを含む完全なデザイン |
| STEP | `名前.step`：ほかの CAD ソフト用のボディ |
| スケッチ DXF | `Sketches/<スケッチ>.dxf`：すべてのコンポーネントのすべてのスケッチ |
| 図面 PDF | `図面.pdf`：全シートを 1 ファイルに |
| 図面 DWG | `図面.dwg`（Fusion のプレビュー API を使用） |
| アップロードファイル | Fusion にアップロードした DXF、STEP、画像などをそのままダウンロード |

`.f3d`/`.f3z` はすべてを保持しますが、開けるのは Fusion だけです（無料の個人用を含むどのライセンス
でも可）。STEP はどこでも開けますが履歴はありません。両方を残しておきましょう。

**`.f3z` を開くには：**「コンピューターから開く」ではなく、Fusion のデータパネルでプロジェクトを開き、
**アップロード（Upload）** で `.f3z` を選びます。デザインと、それが使用しているデザインが表示されます。
このファイルは Autodesk がクラウドで準備するため時間がかかり、1 件ごとにメールが届きます（無視して構いません）。

## Fusion の外：Fusion Lifeboat ウィンドウ

### バックアップタブ

大きなデザインを書き出している間、Fusion はパネルも含めてフリーズします。**Fusion Lifeboat ウィンドウ**は
バックアップ開始時（または **モニター** ボタン）に Fusion の横に開きます。Fusion の外で動き、
*バックアップ* タブで現在のファイル、経過時間、Fusion がまだプロセッサーを使っているか、進行状況を
表示し続けます。読み取るだけです。

<img src="docs/images/window-backup.png" width="620" alt="Fusion が大きなデザインを処理中のバックアップタブ">

ウィンドウ右下の角は大きなつまみになっています。ドラッグするとサイズを変えられます。

### プレビューとカタログタブ（Fusion なしでも）

各デザインのフォルダーには、Fusion がデータパネルで表示する画像 `preview.png` が保存され、Windows
エクスプローラーではそれがフォルダーアイコンになります（`folder.ico` と `desktop.ini`、隠しファイル。
ご自身で作成した `desktop.ini` には触れません）。プレビュー対応前に保存したデザインは、
**ツール > 不足しているプレビューを修復** で画像だけをダウンロードできます。デザインは開かず、再書き出しも
しません。2025 年 11 月以降の Fusion が必要です。

同じウィンドウの *カタログ* タブ（**カタログ** ボタン）では、フォルダーツリー、検索、名前順・日付順の
並べ替え付きでバックアップをプレビューの一覧として表示します。ダブルクリックでデザインのフォルダーを開き、
右クリックで `.f3d`（Fusion がインストールされていれば Fusion で）や STEP ファイルを開けます。毎回
バックアップフォルダーを読み直すので、後から追加したデザインや手でコピーしたデザインも表示されます。

<img src="docs/images/window-catalog.png" width="620" alt="カタログタブ">

各バックアップにはウィンドウのコピー（`.fusion-lifeboat/viewer/`）が保存され、ルートに
**Fusion Lifeboat Viewer.cmd** があります。これをダブルクリックすれば、Fusion もアドインも Autodesk
アカウントもない Windows PC でも、別のディスクに移動した後でも、バックアップを閲覧できます。Mac で作成した
バックアップには、代わりに Mac 用の **Fusion Lifeboat Viewer.command** が入ります。

## ツールとヘルプ

<img src="docs/images/panel-tools-settings.png" width="420" alt="パネルの問題、ツール、設定">

### 問題が起きたら

パネルの **問題を報告…** は `.fusion-lifeboat/reports/` に小さな zip を作成し、バージョンを記入済みの
GitHub のバグ報告フォームを開きます。自動では何も送信されません。起きたことを書き、zip をページに
ドラッグしてください。zip にはログの末尾、カウンター、メモリとディスクの数値、バージョン、設定が含まれ、
デザインや書き出したファイルは決して含まれません。**名前を隠す**（既定）では、ハブ、プロジェクト、
フォルダー、ファイルの名前、保存先フォルダー、Windows のユーザー名がコードに置き換えられます。

技術的な詳細（書き込むファイル、開発）は[英語の README](README.md#files-it-writes) をご覧ください。

## プロジェクトを支援する

Fusion Lifeboat は **Zoltan3D**（[zoltan3d.fr](https://zoltan3d.fr)、
[Facebook](https://www.facebook.com/Zoltan3D/)）が開発し、無料で配布しています。デザインを守れたなら、
コーヒー 1 杯分の支援が開発の継続を助けます：

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)**（カードまたは PayPal、単発または毎月）
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

バグの報告、ほかの Fusion ユーザーへの紹介、リポジトリへのスターも助けになります。

## クレジットとライセンス

Fusion Lifeboat は Thomas Kroll 氏の [fusion-export](https://github.com/nofuturekid/fusion-export)
（GPL-3.0-or-later）をもとにしており、その全履歴をこのリポジトリに残しています。ライセンスは
GPL-3.0-or-later（[LICENSE](LICENSE) を参照）で、[NOTICE.md](NOTICE.md) に追加の帰属表示条件があります。
