package com.fraudshield.ai.service

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.ContactsContract
import androidx.core.content.ContextCompat

data class ContactMatch(
    val isSaved: Boolean,
    val displayName: String?
)

object ContactLookupHelper {

    /**
     * Checks local device contacts ONLY if READ_CONTACTS permission was explicitly granted.
     * Contacts are NEVER uploaded off-device.
     */
    fun lookupLocalContact(context: Context, phoneNumber: String): ContactMatch {
        val granted = ContextCompat.checkSelfPermission(
            context,
            Manifest.permission.READ_CONTACTS
        ) == PackageManager.PERMISSION_GRANTED

        if (!granted || phoneNumber.isBlank()) {
            return ContactMatch(isSaved = false, displayName = null)
        }

        val uri = Uri.withAppendedPath(
            ContactsContract.PhoneLookup.CONTENT_FILTER_URI,
            Uri.encode(phoneNumber)
        )
        return try {
            context.contentResolver.query(
                uri,
                arrayOf(ContactsContract.PhoneLookup.DISPLAY_NAME),
                null,
                null,
                null
            )?.use { cursor ->
                if (cursor.moveToFirst()) {
                    val nameIdx = cursor.getColumnIndex(ContactsContract.PhoneLookup.DISPLAY_NAME)
                    val name = if (nameIdx >= 0) cursor.getString(nameIdx) else null
                    ContactMatch(isSaved = true, displayName = name)
                } else {
                    ContactMatch(isSaved = false, displayName = null)
                }
            } ?: ContactMatch(isSaved = false, displayName = null)
        } catch (_: Exception) {
            ContactMatch(isSaved = false, displayName = null)
        }
    }
}
