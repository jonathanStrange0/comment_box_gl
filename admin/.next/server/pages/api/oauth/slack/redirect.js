"use strict";
(() => {
var exports = {};
exports.id = 165;
exports.ids = [165];
exports.modules = {

/***/ 3524:
/***/ ((module) => {

module.exports = require("@prisma/client");

/***/ }),

/***/ 2167:
/***/ ((module) => {

module.exports = require("axios");

/***/ }),

/***/ 3000:
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

// ESM COMPAT FLAG
__webpack_require__.r(__webpack_exports__);

// EXPORTS
__webpack_require__.d(__webpack_exports__, {
  "default": () => (/* binding */ handler)
});

// EXTERNAL MODULE: external "axios"
var external_axios_ = __webpack_require__(2167);
var external_axios_default = /*#__PURE__*/__webpack_require__.n(external_axios_);
;// CONCATENATED MODULE: external "form-data"
const external_form_data_namespaceObject = require("form-data");
var external_form_data_default = /*#__PURE__*/__webpack_require__.n(external_form_data_namespaceObject);
// EXTERNAL MODULE: external "@prisma/client"
var client_ = __webpack_require__(3524);
;// CONCATENATED MODULE: ./pages/api/oauth/slack/redirect.js



const prisma = new client_.PrismaClient();
async function handler(req, res) {
    // const session = await getSession({ req });
    // console.log("Session Object:", session)
    // if (!session) {
    //   return res
    //     .status(404)
    //     .json({ message: "Unauthorized - please login or create an account" });
    // }
    if (req.method === "GET") {
        try {
            const config = {
                headers: {
                    "content-type": "application/x-www-form-urlencoded"
                }
            };
            const code = req.query.code;
            const userId = req.query.state;
            console.log("state:", userId);
            const form = new (external_form_data_default())();
            form.append("client_id", process.env.NEXT_PUBLIC_SLACK_CLIENT_ID);
            form.append("client_secret", process.env.SLACK_CLIENT_SECRET);
            form.append("code", code);
            form.append("grant_type", "authorization_code");
            form.append("redirect_uri", process.env.NEXT_PUBLIC_SLACK_REDIRECT_URL);
            const slack_res = await external_axios_default().post(process.env.SLACK_OAUTH_EXCHANGE_URL, form, config);
            slack_res.data && console.log(slack_res.data);
            //TODO: Write slack data to database
            //create user
            // add team
            // retail auth object
            const bot_data = await external_axios_default().get("https://slack.com/api/auth.test", {
                headers: {
                    "content-type": "application/json",
                    Authorization: `Bearer ${slack_res.data.access_token}`
                }
            });
            bot_data.data && console.log(bot_data.data);
            if (slack_res.data && slack_res.data.ok) {
                if (bot_data.data && bot_data.data.ok) {
                    // add to database:
                    const slackUser = await prisma.slackUser.upsert({
                        where: {
                            userId: userId
                        },
                        create: {
                            authObject: slack_res.data,
                            teamId: slack_res.data.team.id,
                            teamName: slack_res.data.team.name,
                            accessToken: slack_res.data.access_token,
                            slackUserId: slack_res.data.authed_user.id,
                            botId: bot_data.data.bot_id,
                            botUserId: bot_data.data.user_id,
                            userId: userId
                        },
                        update: {
                            authObject: slack_res.data,
                            accessToken: slack_res.data.access_token,
                            botId: bot_data.data.bot_id,
                            botUserId: bot_data.data.user_id
                        }
                    });
                }
                console.log("we should redirect now...");
                res.redirect(`${process.env.HOST}?slack_install=ok`);
            // res.status(200).json(slack_res.data);
            } else {
                throw new Error();
            }
        } catch (error) {
            console.error("\n\n\n\n\n\n\n\n\n", error);
            res.status(500).json({
                messgae: "something went wrong"
            });
        }
    } else {
        res.setHeader("Allow", [
            "GET"
        ]);
        res.status(405).json({
            message: `HTTP method ${req.method} is not supported.`
        });
    }
};


/***/ })

};
;

// load runtime
var __webpack_require__ = require("../../../../webpack-api-runtime.js");
__webpack_require__.C(exports);
var __webpack_exec__ = (moduleId) => (__webpack_require__(__webpack_require__.s = moduleId))
var __webpack_exports__ = (__webpack_exec__(3000));
module.exports = __webpack_exports__;

})();