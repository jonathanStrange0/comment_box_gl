"use strict";
(() => {
var exports = {};
exports.id = 18;
exports.ids = [18];
exports.modules = {

/***/ 3524:
/***/ ((module) => {

module.exports = require("@prisma/client");

/***/ }),

/***/ 2167:
/***/ ((module) => {

module.exports = require("axios");

/***/ }),

/***/ 847:
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   "default": () => (/* binding */ handler)
/* harmony export */ });
/* harmony import */ var axios__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(2167);
/* harmony import */ var axios__WEBPACK_IMPORTED_MODULE_0___default = /*#__PURE__*/__webpack_require__.n(axios__WEBPACK_IMPORTED_MODULE_0__);
/* harmony import */ var _prisma_client__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(3524);
/* harmony import */ var _prisma_client__WEBPACK_IMPORTED_MODULE_1___default = /*#__PURE__*/__webpack_require__.n(_prisma_client__WEBPACK_IMPORTED_MODULE_1__);


const prisma = new _prisma_client__WEBPACK_IMPORTED_MODULE_1__.PrismaClient();
async function handler(req, res) {
    if (req.method === "POST") {
        try {
            const userId = req.body.user;
            const slackUser = userId ? await prisma.slackUser.findUnique({
                where: {
                    userId: userId
                }
            }) : null;
            console.log("found slack user:", slackUserTeamId);
            const config = {
                headers: {
                    "content-type": "application/json",
                    Authorization: `Bearer ${slackUser.accessToken}`
                }
            };
            const slack_res = await axios__WEBPACK_IMPORTED_MODULE_0___default().post(process.env.SLACK_OAUTH_UNINSTALL_URL, {
                app_id: slackUser.authObject.app_id,
                team_id: slackUser.teamId
            }, config);
            slack_res.data && console.log(slack_res.data);
            //TODO: Write slack data to database
            //create user
            // add team
            // retail auth object
            if (slack_res.data && slack_res.data.ok) {
                // add to database:
                const nullifiedUser = await prisma.slackUser.update({
                    where: {
                        userId: userId
                    },
                    authObject: {},
                    accessToken: null,
                    botId: null,
                    botUserId: null,
                    teamName: null,
                    teamId: null,
                    accessToken: null,
                    slackUserId: null
                });
                console.log(`nullified User: ${nullifiedUser.data}`);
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
            "POST"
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
var __webpack_exports__ = (__webpack_exec__(847));
module.exports = __webpack_exports__;

})();