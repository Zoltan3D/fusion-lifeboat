# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **日本語**

### Autodesk Fusion のすべてのデザインを、自分のディスクにバックアップ。

無料のオープンソース。Windows と Mac に対応。

[![ダウンロード](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![一覧を作成し、バックアップを開始し、Fusion なしでデザインを閲覧](docs/images/demo-ja.gif)

- 📁 **フォルダー構成をそのまま保持**：同じハブ、プロジェクト、フォルダー。デザインごとに 1 つのフォルダー
- 💾 **必要なものをすべて保存**：Fusion アーカイブ（`.f3d`/`.f3z`）、STEP、スケッチ（DXF）、図面（PDF）
- 🔁 Fusion がクラッシュしても、**止まったところから再開**
- ⚡ **次回からは、新しいものと変更されたものだけ**
- 🖼️ Fusion なしで閲覧できる、**プレビュー付きカタログ**
- 🔔 **更新をお知らせ**し、承認すればインストール

日本語、英語、フランス語、ドイツ語、イタリア語、スペイン語、ポルトガル語（ブラジル）に対応しています。

> [!IMPORTANT]
> **公式の配布元はこのページだけで、Fusion Lifeboat は無料です。** 寄付は任意で、私の [Ko-fi](https://ko-fi.com/zoltan3d) と [PayPal](https://paypal.me/Zoltan3D) のリンクからのみ受け付けています。それ以外の場所でお金を請求されたら、それは詐欺です。

## はじめに

1. [最新リリース](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)から `FusionLifeboat-x.y.z.zip` を**ダウンロード**して展開します。Windows と Mac で同じファイルです。（緑色の *Code* ボタンではありません。）
2. **`FusionLifeboat` フォルダー**を Fusion のアドインフォルダーに移動します：
   - Windows：エクスプローラーのアドレスバーに `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac：Finder の *移動 > フォルダへ移動* で `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. Fusion で **ユーティリティ > アドイン > スクリプトとアドイン** を開き、**アドイン** タブで **FusionLifeboat** を選んで **実行** をクリックします（毎回使うなら *起動時に実行* にチェック）。

次に **Fusion Lifeboat** ボタンをクリックし、フォルダーを選んで、**一覧を作成**、**バックアップ開始**。これだけです。

## 始める前に知っておくこと

- **Fusion が固まったように見えます。** 実際には、デザインを 1 つずつ開いてエクスポートしています。横の小さなウィンドウに進行状況が表示されます。その間は Fusion を使わないでください。ほかのプログラムは使えます。
- **最初のバックアップには時間がかかります**。数百のデザインがある場合は数時間です。一時停止や停止をして、後で続けることもできます。
- **Mac 版はベータ版です。** 3 名のユーザーが自分の Mac で完全なバックアップに成功しましたが、私は Mac を持っていません。[結果を教えてください](https://github.com/Zoltan3D/fusion-lifeboat/issues/1)。[Mac ガイド](docs/MACOS.md)（英語）もご覧ください。

> [!CAUTION]
> **Autodesk からメールが届きますが、正常です。** ほかのデザインを使用するデザイン（リンクされた部品、治具、機械）ごとに 1 通届きます。アドインはほかのすべてを先に保存し、届くメールの件数を知らせ、開始前に確認します。最後にまとめて削除してください。

## よくある質問

**フォルダーは保持されますか？**<br>
はい、Fusion とまったく同じです：`マイハブ / ドローン / マウント / カメラマウント / カメラマウント.f3d`

**デザインが壊れることはありますか？**<br>
デザインを変更することはありません。各デザインを開き、エクスポートし、保存せずに閉じます。

**自動で更新されますか？**<br>
Fusion の起動時に、最大で 1 日 1 回確認し、変更内容を表示します。*はい* をクリックして Fusion を再起動してください。設定とバックアップはそのまま残ります。

**遅いだけですか、それとも止まっていますか？**<br>
Fusion Lifeboat ウィンドウをご覧ください。最後のファイルを保存した時刻からの経過と、直近 1 時間の保存件数が表示されます。長い間動きがない場合は、デザイン名と対処方法を表示します。

**Fusion がクラッシュしました。最初からやり直しですか？**<br>
いいえ。Fusion をもう一度起動すると、約 1 分後にバックアップが自動で続きます。

**デザインを Fusion に戻すには？**<br>
データパネルでプロジェクトを開き、**アップロード（Upload）** をクリックして `.f3d` または `.f3z` を選びます。1 つずつの作業で、「すべて復元」ボタンはありません。

**なぜこんなにメールが届くのですか？**<br>
これらのデザインには `.f3z` が必要で、これは Autodesk のクラウドでしか準備できず、1 件ごとにメールが送信されます。最初の一度だけで、その後は編集したデザインの分だけです。Fusion 自身の *Job Status* ウィンドウも開きますが、閉じても構いません。

**バックアップをほかのソフトで開けますか？**<br>
STEP ファイルはほとんどのソフトで開けますが、履歴は含まれません。`.f3d` と `.f3z` はすべてを保持しますが、Fusion でしか開けません。

**サブスクリプションの期限が切れました。使えますか？**<br>
Fusion でまだデザインを開ける場合に限ります。アドインもデザインを開く必要があるためです。Autodesk によると、サブスクリプション終了後も[ファイルは 365 日間保存されます](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html)。早めのバックアップをおすすめします。

詳しくは **[完全ガイド](docs/GUIDE.ja.md)** をご覧ください。問題がある場合は、パネルの *ツール > 問題を報告* を使うか、[Issue を作成](https://github.com/Zoltan3D/fusion-lifeboat/issues)してください。

## 作った理由

[Zoltan3D](https://zoltan3d.fr) の Zoltan です。Autodesk のクラウドに 1,000 件以上のデザインがあり、手元にはコピーがありませんでした。試したエクスポート用アドインは、Fusion がクラッシュするまで PC のメモリを使い切り、何が保存されたのか分からないまま最初からやり直しでした。そこで、自分に必要なものを作りました。

無料です。これからもずっと無料です。お役に立てたら、**[Ko-fi](https://ko-fi.com/zoltan3d)** または **[PayPal](https://paypal.me/Zoltan3D)** でコーヒーをごちそうしていただけるとうれしいです。⭐ やほかの Fusion ユーザーへの紹介も大きな助けになります。

## ありがとうございます

Atran Machining さん、charlie-x さん、DangerousBroccoli679 さん、Nali01 さん、b_bentt さん、そしてテストや報告をしてくださるすべての方へ。皆さんのおかげで、このプロジェクトは良くなっています。

Fusion Lifeboat は Thomas Kroll 氏の [fusion-export](https://github.com/nofuturekid/fusion-export) から始まりました。その全履歴はここに保存されています（[NOTICE.md](NOTICE.md) を参照）。

---

ライセンス：GPL-3.0-or-later（[LICENSE](LICENSE) を参照）。[NOTICE.md](NOTICE.md) の帰属表示条項が付きます。Autodesk との提携、承認、サポートの関係はありません。Autodesk および Fusion は Autodesk, Inc. の商標です。
