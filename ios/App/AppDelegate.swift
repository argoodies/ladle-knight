import UIKit
import WebKit
import GameKit
import StoreKit

// Thin native shell: the whole game is the bundled web/index.html, shown full screen in a WKWebView.
@main
class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        let window = UIWindow(frame: UIScreen.main.bounds)
        window.rootViewController = GameViewController()
        window.makeKeyAndVisible()
        self.window = window
        return true
    }

    // going to the background: fade the sound out and pause it, so nothing crackles or hisses on the way out
    func applicationWillResignActive(_ application: UIApplication) {
        (window?.rootViewController as? GameViewController)?.hush()
    }

    // back from the background: let the game check that its sound still works (it restarts itself if not)
    func applicationDidBecomeActive(_ application: UIApplication) {
        (window?.rootViewController as? GameViewController)?.wake()
    }
}

final class GameViewController: UIViewController, WKScriptMessageHandler {
    private var webView: WKWebView!

    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .portrait }

    func hush() {
        webView?.evaluateJavaScript("window.__hush && window.__hush()", completionHandler: nil)
    }

    func wake() {
        webView?.evaluateJavaScript("window.__wake && window.__wake()", completionHandler: nil)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .black // the launch screen is black too; the game fades in from it

        let config = WKWebViewConfiguration()
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []
        // no long-press callout / text selection inside the game
        let css = "*{-webkit-touch-callout:none;-webkit-user-select:none}"
        let js = "var s=document.createElement('style');s.textContent='\(css)';document.documentElement.appendChild(s);"
        config.userContentController.addUserScript(
            WKUserScript(source: js, injectionTime: .atDocumentEnd, forMainFrameOnly: true))
        config.userContentController.add(self, name: "gc")

        webView = WKWebView(frame: view.bounds, configuration: config)
        webView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        webView.isOpaque = false
        webView.backgroundColor = view.backgroundColor
        webView.scrollView.backgroundColor = view.backgroundColor
        webView.scrollView.isScrollEnabled = false
        webView.scrollView.bounces = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.allowsLinkPreview = false
        view.addSubview(webView)

        guard let url = Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "web") else {
            fatalError("web/index.html missing from the app bundle")
        }
        webView.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        signIn()
    }

    // Game Center: sign in once at launch, then send up whatever was earned before sign-in
    private func signIn() {
        GKLocalPlayer.local.authenticateHandler = { [weak self] viewController, error in
            guard let self = self else { return }
            if let viewController = viewController {
                self.present(viewController, animated: true)
            } else if GKLocalPlayer.local.isAuthenticated {
                self.log("gc signed in")
                self.webView?.evaluateJavaScript("window.__scSync && window.__scSync()", completionHandler: nil)
            } else {
                self.log("gc not signed in" + (error.map { ": \($0.localizedDescription)" } ?? ""))
            }
        }
    }

    // a line into the game's own log (the developer panel's "copy the log")
    private func log(_ s: String) {
        DispatchQueue.main.async { [weak self] in
            let q = s.replacingOccurrences(of: "\\", with: "\\\\").replacingOccurrences(of: "'", with: "\\'").replacingOccurrences(of: "\n", with: " ")
            self?.webView?.evaluateJavaScript("console.log('\(q)')", completionHandler: nil)
        }
    }

    // the game reports an achievement: {t: 'ach', id: 'sc.<name>'}; or asks for a rating: {t: 'rate'}
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        if message.name == "gc", let body = message.body as? [String: Any], body["t"] as? String == "rate" {
            askRating(); return
        }
        if message.name == "gc", let body = message.body as? [String: Any], body["t"] as? String == "rateDebug" {
            debugRating(); return
        }
        // a leaderboard score: {t: 'score', id: 'sc.lb_<name>', n: total} (the cat strokes, MELO 2026-12-15)
        if message.name == "gc", let body = message.body as? [String: Any], body["t"] as? String == "score" {
            guard let id = body["id"] as? String, let n = (body["n"] as? NSNumber)?.intValue else { return }
            guard GKLocalPlayer.local.isAuthenticated else { log("gc score \(id) \(n): not signed in to Game Center"); return }
            GKLeaderboard.submitScore(n, context: 0, player: GKLocalPlayer.local, leaderboardIDs: [id]) { [weak self] err in
                self?.log("gc score \(id) \(n): " + (err.map { "error \($0.localizedDescription)" } ?? "sent"))
                // then read the board back, so the developer log shows whether it took (MELO 2026-12-16: nothing showed up)
                GKLeaderboard.loadLeaderboards(IDs: [id]) { boards, err in
                    guard let board = boards?.first else {
                        self?.log("gc board \(id): " + (err.map { "error \($0.localizedDescription)" } ?? "not found")); return
                    }
                    let occ = board.startDate.map { "occurrence from \($0)" } ?? "no active occurrence"
                    board.loadEntries(for: .global, timeScope: .allTime, range: NSRange(location: 1, length: 10)) { me, _, total, err in
                        self?.log("gc board \(id): \(occ), \(total) players, me " + (me.map { "\($0.score) #\($0.rank)" } ?? "none")
                                  + (err.map { ", error \($0.localizedDescription)" } ?? ""))
                    }
                }
            }
            return
        }
        guard message.name == "gc", let body = message.body as? [String: Any], body["t"] as? String == "ach",
              let id = body["id"] as? String, GKLocalPlayer.local.isAuthenticated else { return }
        let achievement = GKAchievement(identifier: id)
        achievement.percentComplete = 100
        achievement.showsCompletionBanner = true
        GKAchievement.report([achievement], withCompletionHandler: nil)
    }

    // the App Store rating sheet, once ever (iOS also skips it for anyone who has already rated, and limits it to 3 a year)
    private func askRating() {
        let key = "ratingAsked"
        guard !UserDefaults.standard.bool(forKey: key),
              let scene = view.window?.windowScene else { return }
        UserDefaults.standard.set(true, forKey: key)
        SKStoreReviewController.requestReview(in: scene)
    }

    // developer mode: ask now, whatever the once-only flag says, then tell the game whether the sheet came up.
    // iOS gives no answer of its own, so look for the sheet's window a moment later; TestFlight builds never show it.
    private func debugRating() {
        if Bundle.main.appStoreReceiptURL?.lastPathComponent == "sandboxReceipt" { reportRating("testflight"); return }
        guard let scene = view.window?.windowScene else { reportRating("rated"); return }
        SKStoreReviewController.requestReview(in: scene)
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
            let shown = scene.windows.contains { !$0.isHidden && String(describing: type(of: $0)).contains("SKStoreReview") }
            self?.reportRating(shown ? "shown" : "rated")
        }
    }

    private func reportRating(_ result: String) {
        webView?.evaluateJavaScript("window.__rateResult && window.__rateResult('\(result)')", completionHandler: nil)
    }
}
