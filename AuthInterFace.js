var AuthInterFace = (function() {
	var ePortalUrl = "";
	function post(url, data,callback) {
		var thePost = (window.XMLHttpRequest) ? new XMLHttpRequest() : new ActiveXObject("Microsoft.XMLHTTP");
		thePost.open("POST", url, true);
		thePost.setRequestHeader("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8");
		thePost.onreadystatechange=function() {
			if (thePost.readyState == 4 && thePost.status == 200) {
				if(thePost.responseText&&thePost.responseText!=""){
					if(callback){
						callback(eval("("+thePost.responseText+")"));
					}
				}
			}
		}
		thePost.send(data);
	}
	return {
		init:function(url){
			ePortalUrl=url + "InterFace.do?method=";
		},
		login : function(userId, password, service, queryString,operatorPwd,operatorUserId,validcode,passwordEncrypt,callback) {
			/* 1. */
			var content = "userId=" + userId + "&password=" + password + "&service=" + service + "&queryString=" + queryString+"&operatorPwd="+operatorPwd+"&operatorUserId="+operatorUserId+"&validcode="+validcode+"&passwordEncrypt="+passwordEncrypt;
			post(ePortalUrl + "login", content, callback);
		},
		keepalive : function(userIndex,callback) {
			/* 2. */
			var content = "userIndex=" + userIndex;
			post(ePortalUrl + "keepalive", content,callback);
		},
		getOnlineUserInfo : function(userIndex,callback) {
			/* 3. */
			var content = "userIndex=" + userIndex;
			post(ePortalUrl + "getOnlineUserInfo", content,callback);
		},
		freshOnlineUserInfo : function(userIndex,callback) {
			var content = "userIndex=" + userIndex;
			post(ePortalUrl + "freshOnlineUserInfo", content,callback); 
		},
		logout : function(userIndex,callback) {
			/* 4. */
			var content = "userIndex=" + userIndex;
			post(ePortalUrl + "logout", content,callback);
		},
		loginWithQrCode : function(qrCode, queryString,callback) {
			/* 5. */
			var content = "qrCode=" + qrCode + "&queryString=" + queryString;
			post(ePortalUrl + "loginWithQrCode", content,callback);
		},
		visitorReg : function(phoneNum, authCode,validcode,callback) {
			/* 6. */
			var content = "phoneNum=" + phoneNum + "&authCode=" + authCode+"&validcode="+validcode;
			post(ePortalUrl + "visitorReg", content,callback);
		},
		pageInfo : function(queryString,callback) {
			/* 7. */
			var content = "queryString=" + queryString;
			post(ePortalUrl + "pageInfo", content,callback);
		},
		registerMac : function(mac, userIndex,callback) {
			/* 8.MAC */
			var content = "mac=" + mac + "&userIndex=" + userIndex;
			post(ePortalUrl + "registerMac", content,callback);
		},
		cancelMac : function(mac, userIndex,callback) {
			/* 9.MAC */
			var content = "mac=" + mac + "&userIndex=" + userIndex;
			post(ePortalUrl + "cancelMac", content,callback);
		},
		cancelMacWithUserNameAndMac : function(userId, mac,callback) {
			/* 9.MAC */
			var content = "userId=" + userId + "&usermac=" + mac;
			post(ePortalUrl + "cancelMacWithUserNameAndMac", content,callback);
		},
			/*10.*/
		logoutByUserIdAndPass:function (userId,pass,callback){
			var content = "userId=" + userId + "&pass=" + pass;
			post(ePortalUrl + "logoutByUserIdAndPass", content,callback);
		},
		/*11.*/
		switchService:function (userIndex,serviceName,callback){
			var content = "userIndex=" + userIndex + "&serviceName=" + serviceName;
			post(ePortalUrl + "switchService", content,callback);
		},
		//
		getServices:function(queryString,callback){
			post(ePortalUrl+"getServices" + "&queryString=" + queryString,'',callback);
		},
		registerNetWorkProtocol:function(userId,callback){
			var content = "userId=" + userId;
			post(ePortalUrl+"registerNetWorkProtocol",content,callback);
		},
		validateUserName:function(userId,userName,callback){
			var content = "userId=" + userId+"&userName="+userName;
			post(ePortalUrl+"validateUserName",content,callback);
		},
		modifyPass:function(userId,pass,callback){
			var content = "userId=" + userId+"&pass="+pass;
			post(ePortalUrl+"modifyPass",content,callback);
		},
		getToken:function(userId,callback){
			var content = "userId="+userId;
			post(ePortalUrl+"getToken",content,callback);
		},
		//MACMAC
		getMacRegisterState:function(mac,queryString,callback){
			var content = "mac="+mac+"&queryString="+queryString;
			post(ePortalUrl+"getMacRegisterState",content,callback);
		},
		//MAC
		getOnlineStateByMac:function(mac,queryString,callback){
			var content = "mac="+mac+"&queryString="+queryString;
			post(ePortalUrl+"getOnlineStateByMac",content,callback);
		},
		//MAC
		getRealMac:function(mac,queryString,callback){
			var content = "mac="+mac+"&queryString="+queryString;
			post(ePortalUrl+"getRealMac",content,callback);
		},
		//
		loginForVisitor:function(queryString,callback){
			var content = "queryString="+queryString;
			post(ePortalUrl+"loginForVisitor",content,callback);
		}
	};
})();

function getPasswordEntry(password , b){
	//1cookie
	if(b==null||b==""){
		   return encryptedPassword(password);
		}
	//2cookiecookie
	if (b != null && b != "" && b!=password) {
		return encryptedPassword(password);
	}
	//3cookie
	if (b != null && b != "" && b==password) {
		  return password;
	}
}

function encryptedPassword(password){

	//var passwordEncode = encodeURIComponent(encodeURIComponent(password)).split("").reverse().join("");
	var passwordEncode = password.split("").reverse().join("");
	//
	 var publicKeyExponent=document.getElementById("publicKeyExponent").value;
	 var publicKeyModulus=document.getElementById("publicKeyModulus").value;
	 RSAUtils.setMaxDigits(400);
	 var key = new RSAUtils.getKeyPair(publicKeyExponent, "", publicKeyModulus); 
	 var passwordEncry = RSAUtils.encryptedString(key,passwordEncode);//
	 
	 return passwordEncry;
}


function isNull(obj){
	if(undefined==obj || null==obj ||  ''==obj){
		return true;
	}
	return false;
}
